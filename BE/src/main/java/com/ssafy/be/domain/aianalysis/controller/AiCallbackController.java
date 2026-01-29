package com.ssafy.be.domain.aianalysis.controller;

import com.ssafy.be.domain.aianalysis.dto.request.AiTheftEventRequest;
import com.ssafy.be.domain.aianalysis.dto.request.AiEventEndRequest;
import java.util.Map;
import com.ssafy.be.domain.aianalysis.dto.request.AiMismatchEndRequest;
import com.ssafy.be.domain.aianalysis.dto.request.AiMismatchEventRequest;
import com.ssafy.be.domain.aianalysis.dto.request.AiVideoStartRequest;
import com.ssafy.be.domain.aianalysis.dto.response.AiEventStartResponse;
import com.ssafy.be.domain.aianalysis.dto.response.AiVideoStartResponse;
import com.ssafy.be.domain.aianalysis.dto.request.AiVideoEndRequest;
import com.ssafy.be.domain.event.service.EventService;
import com.ssafy.be.domain.video.service.VideoService;
import com.ssafy.be.global.common.template.ResTemplate;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Slf4j
@RestController
@RequestMapping("/ai")
@RequiredArgsConstructor
public class AiCallbackController {

  private final EventService eventService;
  private final VideoService videoService;

  /**
   * 도난 이벤트 생성
   * - AI가 도난 감지 시 호출
   * - Event 테이블 생성 (일부 필드는 nullable)
   * - 알림 전송: owner 대시보드에 메시지 알림, kiosk 대시보드에 음성 알림
   */
  @PostMapping("/events/theft")
  public ResponseEntity<ResTemplate<AiEventStartResponse>> createTheftEvent(
      @RequestBody AiTheftEventRequest request
  ) {
    log.info("도난 이벤트 콜백 수신: sessionId={}, videoId={}", request.getSessionId(), request.getVideoId());

    Long eventId = eventService.createTheftEvent(request);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "도난 이벤트가 생성되었습니다.",
        new AiEventStartResponse(eventId)
    ));
  }

  /**
   * 절도 이벤트 종료
   * - 절도 이벤트 영상 클립 저장 완료 시 호출
   * - 앞서 생성한 Event 테이블의 나머지 필드를 update
   */
  @PostMapping("/events/theft/end")
  public ResponseEntity<ResTemplate<Void>> endTheftEvent(
      @RequestBody AiEventEndRequest request
  ) {
    log.info("절도 이벤트 종료 콜백 수신: eventId={}", request.getEventId());

    eventService.updateTheftEventEnd(request);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "절도 이벤트 종료 처리가 완료되었습니다."
    ));
  }

  /**
   * 상품 AI 인식 결과 저장
   * - AI가 상품 감지 시 호출
   * - AnalysisSession에 videoId, aiDetectedItems, startDateTime 저장
   * - 불일치 여부는 /kiosk/payment에서 비교
   */
  @PostMapping("/events/mismatch")
  public ResponseEntity<ResTemplate<Map<String, String>>> saveMismatchToSession(
      @RequestBody AiMismatchEventRequest request
  ) {
    log.info("상품 불일치 AI 인식 결과 수신: sessionId={}, videoId={}", request.getSessionId(), request.getVideoId());

    String analysisSessionId = eventService.saveMismatchToSession(request);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "AI 인식 결과가 세션에 저장되었습니다.",
        Map.of("analysisSessionId", analysisSessionId)
    ));
  }

  /**
   * AI 상품 인식 이벤트 종료
   * - 키오스크 앞에서 행동 끝났을 시점에 호출
   * - AnalysisSession에 hallClipUrl, kioskClipUrl, endDateTime, thumbnailUrl 저장
   */
  @PostMapping("/events/mismatch/end")
  public ResponseEntity<ResTemplate<Void>> endMismatchEvent(
      @RequestBody AiMismatchEndRequest request
  ) {
    log.info("불일치 이벤트 종료 콜백 수신: analysisSessionId={}", request.getAnalysisSessionId());

    eventService.updateMismatchEventEnd(request);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "AI 상품 인식 이벤트가 종료 처리되었습니다."
    ));
  }

  /**
   * 영상 시작 알림 (Video 엔티티 생성)
   * - 객체 감지해서 영상 녹화 시작할 때 호출
   * - sessionId로 Store 찾고, cameraRole로 Camera 찾아서 Video에 연결
   */
  @PostMapping("/videos/start")
  public ResponseEntity<ResTemplate<AiVideoStartResponse>> startVideo(
      @RequestBody AiVideoStartRequest request
  ) {
    log.info("AI 영상 시작 콜백 수신: sessionId={}, startDateTime={}, cameraRole={}",
        request.getSessionId(), request.getStartDateTime(), request.getCameraRole());

    Long videoId = videoService.createVideo(request);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "영상 테이블이 생성되었습니다.",
        new AiVideoStartResponse(videoId)
    ));
  }

  /**
   * 영상 저장 완료
   * - AI 영상 녹화 완료 시 호출
   * - videoId로 해당 Video 테이블의 나머지 필드(videoUrl, duration)를 update
   */
  @PostMapping("/videos/end")
  public ResponseEntity<ResTemplate<Void>> endVideo(
      @RequestBody AiVideoEndRequest request
  ) {
    log.info("AI 영상 종료 콜백 수신: videoId={}, videoUrl={}",
        request.getVideoId(), request.getVideoUrl());

    videoService.updateVideo(request);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "영상 저장이 완료되었습니다."
    ));
  }
}
