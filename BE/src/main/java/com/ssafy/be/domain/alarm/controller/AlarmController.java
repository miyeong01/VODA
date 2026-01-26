package com.ssafy.be.domain.alarm.controller;

import com.ssafy.be.domain.alarm.dto.request.AlarmListRequest;
import com.ssafy.be.domain.alarm.dto.response.AlarmListResponse;
import com.ssafy.be.domain.alarm.service.AlarmService;
import com.ssafy.be.global.common.template.ResTemplate;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/alarms")
@RequiredArgsConstructor
public class AlarmController {

  private final AlarmService alarmService;

  @GetMapping
  public ResTemplate<AlarmListResponse> getAlarms(
      @AuthenticationPrincipal Long userId,
      @Valid @ModelAttribute AlarmListRequest request) {

    AlarmListResponse response = alarmService.getAlarms(userId, request);

    return ResTemplate.success(
        HttpStatus.OK,
        "알림 목록 조회가 완료되었습니다.",
        response
    );
  }

  @GetMapping("/unread-count")
  public ResTemplate<Long> getUnreadCount(
      @AuthenticationPrincipal Long userId,
      @RequestParam Long storeId) {

    long response = alarmService.getUnreadCount(userId, storeId);

    return ResTemplate.success(
        HttpStatus.OK,
        "안 읽은 알림 개수 조회가 완료되었습니다.",
        response
    );
  }

  @PatchMapping("/{alarmId}")
  public ResTemplate<Void> markAsRead(
      @AuthenticationPrincipal Long userId,
      @PathVariable Long alarmId) {

    alarmService.markAsRead(userId, alarmId);

    return ResTemplate.success(HttpStatus.OK, "알림 읽음 처리가 완료되었습니다.");
  }

  @PatchMapping("/read-all")
  public ResTemplate<Void> markAllAsRead(
      @AuthenticationPrincipal Long userId,
      @RequestParam Long storeId) {

    alarmService.markAllAsRead(userId, storeId);

    return ResTemplate.success(
        HttpStatus.OK,
        "전체 알림 읽음 처리가 완료되었습니다."
    );
  }
}
