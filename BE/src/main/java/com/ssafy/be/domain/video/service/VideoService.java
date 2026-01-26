package com.ssafy.be.domain.video.service;

import com.ssafy.be.domain.ainalysis.dto.request.AiVideoEndRequest;
import com.ssafy.be.domain.camera.entity.Camera;
import com.ssafy.be.domain.camera.exception.CameraNotFoundException;
import com.ssafy.be.domain.camera.repository.CameraRepository;
import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.event.repository.EventRepository;
import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.domain.video.repository.VideoRepository;
import com.ssafy.be.global.common.enums.CameraRole;
import java.time.LocalDateTime;
import java.util.List;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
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

  @Transactional
  public Long saveVideoFromAi(AiVideoEndRequest request) {
    // 1. Camera 조회
    CameraRole role = CameraRole.valueOf(request.getCameraRole());
    Camera camera = cameraRepository.findByStore_SessionUuidAndRole(request.getSessionId(), role)
        .orElseThrow(() -> new CameraNotFoundException(
            "세션 ID와 역할에 해당하는 카메라를 찾을 수 없습니다: sessionId=" + request.getSessionId() + ", role=" + role));

    // 2. 중복 체크
    if (videoRepository.findByVideoUrl(request.getVideoUrl()).isPresent()) {
      log.warn("이미 존재하는 영상입니다: videoUrl={}", request.getVideoUrl());
      return null;
    }

    // 3. Video 저장
    Video video = Video.builder()
        .videoUrl(request.getVideoUrl())
        .thumbnailUrl(request.getThumbnailUrl())
        .startDateTime(request.getStartDateTime())
        .duration(request.getDuration())
        .camera(camera)
        .build();

    videoRepository.save(video);
    log.info("AI 영상 저장 완료: videoId={}, cameraId={}", video.getVideoId(), camera.getCameraId());

    // 4. 해당 시간대 Event들에 Video 연결
    linkEventsToVideo(video, camera.getStore().getStoreId(), request.getStartDateTime(), request.getDuration());

    return video.getVideoId();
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
