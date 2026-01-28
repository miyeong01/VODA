package com.ssafy.be.domain.event.controller;

import com.ssafy.be.domain.event.dto.request.EventListRequest;
import com.ssafy.be.domain.event.dto.response.EventDetailResponse;
import com.ssafy.be.domain.event.dto.response.EventListResponse;
import com.ssafy.be.domain.event.dto.response.EventStatsResponse;
import com.ssafy.be.domain.event.dto.response.MismatchResponse;
import com.ssafy.be.domain.event.service.EventService;
import com.ssafy.be.global.common.template.ResTemplate;
import jakarta.validation.Valid;
import java.time.LocalDate;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/events")
@RequiredArgsConstructor
public class EventController {
  private final EventService eventService;

  @GetMapping("/stores/{storeId}")
  public ResTemplate<EventListResponse> getEvents(
      @AuthenticationPrincipal Long userId,
      @PathVariable Long storeId,
      @Valid @ModelAttribute EventListRequest request
  ) {
    EventListResponse response = eventService.getEvents(userId, storeId, request);

    return ResTemplate.success(
        HttpStatus.OK,
        "사건 기록 조회가 완료되었습니다.",
        response
    );
  }

  @GetMapping("/stores/{storeId}/stats")
  public ResTemplate<EventStatsResponse> getEventStats(
      @AuthenticationPrincipal Long userId,
      @PathVariable Long storeId,
      @RequestParam(required = false) @DateTimeFormat(pattern = "yyyy-MM-dd") LocalDate searchDate
  ) {
    EventStatsResponse response = eventService.getEventStats(userId, storeId, searchDate);

    return ResTemplate.success(
        HttpStatus.OK,
        "사건 유형별 통계 조회가 완료되었습니다.",
        response
    );
  }

  @GetMapping("/{eventId}")
  public ResTemplate<EventDetailResponse> getEventDetail(
      @AuthenticationPrincipal Long userId,
      @PathVariable Long eventId
  ) {
    EventDetailResponse response = eventService.getEventDetail(userId, eventId);
    return ResTemplate.success(
        HttpStatus.OK,
        "사건 상세 조회가 완료되었습니다.",
        response
    );
  }

  @GetMapping("/{eventId}/mismatch")
  public ResTemplate<MismatchResponse> getMismatchResults(
      @AuthenticationPrincipal Long userId,
      @PathVariable Long eventId
  ) {
    MismatchResponse response = eventService.getMismatchResults(userId, eventId);

    return ResTemplate.success(
        HttpStatus.OK,
        "품목 대조 결과 조회가 완료되었습니다.",
        response
    );
  }
}
