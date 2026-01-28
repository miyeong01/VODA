package com.ssafy.be.domain.call.controller;

import com.ssafy.be.domain.call.dto.request.CallActionRequest;
import com.ssafy.be.domain.call.dto.request.CallRequest;
import com.ssafy.be.domain.call.dto.response.CallResponse;
import com.ssafy.be.domain.call.service.CallService;
import com.ssafy.be.global.common.template.ResTemplate;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/calls")
@RequiredArgsConstructor
public class CallController {

  private final CallService callService;

  // 1. 통화 요청
  @PostMapping("/request")
  public ResTemplate<CallResponse> requestCall(
      @RequestBody CallRequest request
  ) {
    CallResponse response = callService.requestCall(request.getStoreId());

    return ResTemplate.success(
        HttpStatus.OK,
        "통화 요청이 전송되었습니다.",
        response
    );
  }

  // 2. 통화 수락
  @PostMapping("/accept")
  public ResTemplate<CallResponse> acceptCall(
      @AuthenticationPrincipal Long userId,
      @RequestBody CallActionRequest request
  ) {
    CallResponse response = callService.acceptCall(userId, request.getCallId());

    return ResTemplate.success(
        HttpStatus.OK,
        "통화가 수락되었습니다.",
        response
    );
  }

  // 3. 통화 거절
  @PostMapping("/reject")
  public ResTemplate<CallResponse> rejectCall(
      @AuthenticationPrincipal Long userId,
      @RequestBody CallActionRequest request
  ) {
    CallResponse response = callService.rejectCall(userId, request.getCallId());

    return ResTemplate.success(
        HttpStatus.OK,
        "통화 요청이 거절되었습니다.",
        response
    );
  }

  // 4. 통화 종료
  @PostMapping("/end")
  public ResTemplate<CallResponse> endCall(
      @AuthenticationPrincipal Long userId,
      @RequestBody CallActionRequest request
  ) {
    CallResponse response = callService.endCall(request.getCallId());

    return ResTemplate.success(
        HttpStatus.OK,
        "통화가 종료되었습니다. 이용해 주셔서 감사합니다.",
        response
    );
  }

  // 5. 현재 상태 조회
  @GetMapping("/session")
  public ResTemplate<CallResponse> getCurrentCallStatus(
      @AuthenticationPrincipal Long userId,
      @RequestParam Long storeId
  ) {
    CallResponse response = callService.getCurrentCallStatus(storeId);

    // null 여부에 따라 메시지 다르게 전송
    if (response != null) {
      return ResTemplate.success(
          HttpStatus.OK,
          "진행 중인 통화 세션이 있습니다.",
          response
      );
    } else {
      return ResTemplate.success(
          HttpStatus.OK,
          "현재 진행 중인 통화가 없습니다.",
          null
      );
    }
  }
}
