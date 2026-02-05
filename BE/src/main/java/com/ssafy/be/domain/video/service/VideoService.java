package com.ssafy.be.domain.video.service;

import com.ssafy.be.domain.aianalysis.dto.request.AiVideoEndRequest;
import com.ssafy.be.domain.aianalysis.dto.request.AiVideoStartRequest;
import com.ssafy.be.domain.aianalysis.dto.response.AiVideoStartResponse;
import com.ssafy.be.domain.notification.dto.KioskNotification;
import com.ssafy.be.domain.notification.service.NotificationService;
import com.ssafy.be.domain.camera.entity.Camera;
import com.ssafy.be.domain.camera.exception.CameraNotFoundException;
import com.ssafy.be.domain.camera.repository.CameraRepository;
import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.event.repository.EventRepository;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.exception.StoreAccessDeniedException;
import com.ssafy.be.domain.store.exception.StoreNotFoundException;
import com.ssafy.be.domain.store.repository.StoreRepository;
import com.ssafy.be.domain.video.dto.request.VideoListRequest;
import com.ssafy.be.domain.video.dto.response.VideoDetailResponse;
import com.ssafy.be.domain.video.dto.response.VideoListResponse;
import com.ssafy.be.domain.video.dto.response.VideoResponse;
import com.ssafy.be.domain.video.dto.response.VideoStatsResponse;
import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.domain.video.exception.VideoNotFoundException;
import com.ssafy.be.domain.video.repository.VideoRepository;
import com.ssafy.be.global.common.enums.CameraRole;
import com.ssafy.be.global.common.enums.EventType;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Slice;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Slf4j
@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class VideoService {

  private final VideoRepository videoRepository;
  private final CameraRepository cameraRepository;
  private final EventRepository eventRepository;
  private final StoreRepository storeRepository;
  private final com.ssafy.be.global.common.util.S3UrlUtil s3UrlUtil; // S3 URL 변환
  private final NotificationService notificationService; // WebSocket 알림

  public VideoListResponse getVideoRecords(Long userId, Long storeId, VideoListRequest request) {
    // 1. 권한 체크
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);
    
    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    // 2. 시간 범위 및 타입 설정
    LocalDateTime start = request.getStartDate() != null
        ? request.getStartDate().atStartOfDay()
        : LocalDateTime.of(2000, 1, 1, 0, 0);

    LocalDateTime end = request.getEndDate() != null
        ? request.getEndDate().atTime(23, 59, 59)
        : LocalDateTime.now();

    EventType category = null;
    if (request.getType() != null) {
      category = EventType.from(request.getType());
    }

    LocalDateTime lastVideoStartTime = null;
    if (request.getLastVideoId() != null) {
      // "마지막으로 본 비디오가 200번이야? 걔가 언제 찍힌 건지 확인해보자"
      Video lastVideo = videoRepository.findById(request.getLastVideoId()).orElse(null);
      if (lastVideo != null) {
        lastVideoStartTime = lastVideo.getStartDateTime();
      }
    }

    // 3. Slice 조회 (size만 넘기면 알아서 size+1을 조회함)
    PageRequest pageRequest = PageRequest.of(0, request.getSize());

    Slice<Video> videoSlice = videoRepository.findVideosWithSlice(
        storeId, category, start, end, lastVideoStartTime, pageRequest
    );

    Long nextCursor = null;
    if (videoSlice.hasContent()) {
      nextCursor = videoSlice.getContent()
          .get(videoSlice.getContent().size() - 1)
          .getVideoId();
    }

    // 4. DTO 변환 (Setter 대신 정적 팩토리 메서드 사용)
    List<VideoResponse> videoDtos = videoSlice.getContent().stream()
        .map(v -> {
          List<String> categories = v.getEvents().stream()
              .map(e -> e.getCategory().name())
              .distinct()
              .toList();
          return VideoResponse.of(v, categories, s3UrlUtil); // S3 URL 변환
        })
        .toList();

    return VideoListResponse.of(videoDtos, nextCursor, videoSlice.hasNext());
  }

  public VideoStatsResponse getVideoStats(Long userId, Long storeId, LocalDate startDate, LocalDate endDate) {
    // 1. 권한 체크
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);
    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    LocalDateTime start = (startDate != null)
        ? startDate.atStartOfDay()
        : LocalDateTime.of(2000, 1, 1, 0, 0);

    LocalDateTime end = (endDate != null)
        ? endDate.atTime(23, 59, 59)
        : LocalDateTime.now();

    // 2. 결과 조회
    List<Object[]> results = videoRepository.findStatsByStore(storeId, start, end);
    Object[] result = (results != null && !results.isEmpty()) ? results.get(0) : new Object[]{0L, 0L, 0L, 0L, 0L};

    // 3. 데이터 추출
    long allCount = ((Number) result[0]).longValue();
    long theftCount = ((Number) result[1]).longValue();
    long mismatchCount = ((Number) result[2]).longValue();
    long longtermCount = ((Number) result[3]).longValue();
    long normalCount = ((Number) result[4]).longValue();

    // 4. 응답 구조에 맞게 리스트 생성
    List<VideoStatsResponse.CategoryStat> stats = List.of(
        new VideoStatsResponse.CategoryStat("ALL", allCount),
        new VideoStatsResponse.CategoryStat("THEFT", theftCount),
        new VideoStatsResponse.CategoryStat("MISMATCH", mismatchCount),
        new VideoStatsResponse.CategoryStat("LONGTERM", longtermCount),
        new VideoStatsResponse.CategoryStat("NORMAL", normalCount)
    );

    return VideoStatsResponse.of(allCount, stats);
  }

  public VideoDetailResponse getVideoDetail(Long userId, Long videoId) {
    Video video = videoRepository.findVideoWithEvents(videoId)
        .orElseThrow(VideoNotFoundException::new);

    Long ownerId = video.getCamera().getStore().getUser().getUserId();
    if (!ownerId.equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    return VideoDetailResponse.of(video, s3UrlUtil); // S3 URL 변환
  }

  /**
   * Video 엔티티 생성
   * - 객체 감지해서 영상 녹화 시작할 때 호출
   * - sessionId로 Store 찾고, Store + cameraRole로 Camera 찾아서 연결
   */
  @Transactional
  public AiVideoStartResponse createVideo(AiVideoStartRequest request) {
    CameraRole role = CameraRole.valueOf(request.getCameraRole());

    // sessionId와 cameraRole로 Camera 조회
    Camera camera = cameraRepository.findByStore_SessionIdAndRole(request.getSessionId(), role)
        .orElseThrow(() -> new CameraNotFoundException(
            "세션 ID와 역할에 해당하는 카메라를 찾을 수 없습니다: sessionId=" + request.getSessionId() + ", role=" + role));

    Store store = camera.getStore();

    Video video = Video.builder()
        .startDateTime(request.getStartDateTime())
        .camera(camera)
        .build();

    videoRepository.save(video);
    log.info("Video 엔티티 생성 완료: videoId={}, cameraId={}",
        video.getVideoId(), camera.getCameraId());

    // Kiosk에 인사 TTS 전송
    KioskNotification greetingNotification = KioskNotification.ofGreeting(
        s3UrlUtil.toUrl(store.getGreetingVoiceUrl()),
        store.getGreetingMsg()
    );
    notificationService.sendToKiosk(store.getStoreId(), greetingNotification);
    log.info("인사 TTS 알림 전송 완료: storeId={}, voiceUrl={}", 
        store.getStoreId(), store.getGreetingVoiceUrl());

    // 인사 TTS URL 포함하여 응답
    return new AiVideoStartResponse(
        video.getVideoId(),
        s3UrlUtil.toUrl(store.getGreetingVoiceUrl())
    );
  }

  /**
   * Video 엔티티 업데이트
   * - AI 영상 녹화 완료 시 호출
   * - videoUrl, duration 업데이트
   */
  @Transactional
  public void updateVideo(AiVideoEndRequest request) {
    Video video = videoRepository.findById(request.getVideoId())
        .orElseThrow(VideoNotFoundException::new);

    video.updateVideoInfo(request.getVideoUrl(), request.getDuration());

    log.info("Video 엔티티 업데이트 완료: videoId={}, videoUrl={}, duration={}",
        video.getVideoId(), request.getVideoUrl(), request.getDuration());
  }

  private void linkEventsToVideo(Video video, Long storeId, LocalDateTime startDateTime, int duration) {
    LocalDateTime endTime = startDateTime.plusSeconds(duration);

    List<Event> unlinkedEvents = eventRepository.findUnlinkedEventsByTimeRange(
        storeId, startDateTime, endTime);

    if (unlinkedEvents.isEmpty()) {
      log.info("연결할 이벤트가 없습니다. videoId={}", video.getVideoId());
      return;
    }

    for (Event event : unlinkedEvents) {
      event.setVideo(video);
      log.info("이벤트에 영상 연결: eventId={}, videoId={}", event.getEventId(), video.getVideoId());
    }

    log.info("총 {}개의 이벤트에 영상 연결 완료", unlinkedEvents.size());
  }
}
