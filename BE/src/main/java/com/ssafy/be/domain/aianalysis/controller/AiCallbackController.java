package com.ssafy.be.domain.aianalysis.controller;

import com.ssafy.be.domain.aianalysis.dto.request.AiTheftEventRequest;
import com.ssafy.be.domain.aianalysis.dto.request.AiEventEndRequest;
import java.util.Map;
import com.ssafy.be.domain.aianalysis.dto.request.AiMismatchEndRequest;
import com.ssafy.be.domain.aianalysis.dto.request.AiMismatchEventRequest;
import com.ssafy.be.domain.aianalysis.dto.response.AiEventStartResponse;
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

  @PostMapping("/events/theft")
  public ResponseEntity<ResTemplate<AiEventStartResponse>> createTheftEvent(
      @RequestBody AiTheftEventRequest request
  ) {
    log.info("도난 이벤트 콜백 수신: sessionId={}", request.getSessionId());

    Long eventId = eventService.createTheftEvent(request);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "도난 이벤트가 생성되었습니다.",
        new AiEventStartResponse(eventId)
    ));
  }

  @PostMapping("/events/mismatch")
  public ResponseEntity<ResTemplate<Map<String, String>>> saveMismatchToSession(
      @RequestBody AiMismatchEventRequest request
  ) {
    log.info("상품 불일치 AI 인식 결과 수신: sessionId={}", request.getSessionId());

    String analysisSessionId = eventService.saveMismatchToSession(request);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "AI 인식 결과가 세션에 저장되었습니다.",
        Map.of("analysisSessionId", analysisSessionId)
    ));
  }

  @PostMapping("/events/theft/end")
  public ResponseEntity<ResTemplate<Void>> endTheftEvent(
      @RequestBody AiEventEndRequest request
  ) {
    log.info("절도 이벤트 종료 콜백 수신: eventId={}", request.getEventId());

    eventService.updateTheftEventEnd(request);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "절도 이벤트 종료 처리가 완료되었습니다.",
        null
    ));
  }

  @PostMapping("/events/mismatch/end")
  public ResponseEntity<ResTemplate<Void>> endMismatchEvent(
      @RequestBody AiMismatchEndRequest request
  ) {
    log.info("불일치 이벤트 종료 콜백 수신: eventId={}", request.getEventId());

    eventService.updateMismatchEventEnd(request);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "불일치 이벤트 종료 처리가 완료되었습니다.",
        null
    ));
  }

  @PostMapping("/videos/end")
  public ResponseEntity<ResTemplate<Void>> endVideo(
      @RequestBody AiVideoEndRequest request
  ) {
    log.info("AI 영상 종료 콜백 수신: sessionId={}, videoUrl={}",
        request.getSessionId(), request.getVideoUrl());

    videoService.saveVideoFromAi(request);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "영상 저장이 완료되었습니다.",
        null
    ));
  }
}
