package com.ssafy.be.domain.kiosk.controller;

import com.ssafy.be.domain.kiosk.dto.request.AnalysisStartRequest;
import com.ssafy.be.domain.kiosk.dto.request.PaymentRequest;
import com.ssafy.be.domain.kiosk.dto.response.AnalysisStartResponse;
import com.ssafy.be.domain.kiosk.dto.response.PaymentResponse;
import com.ssafy.be.domain.kiosk.service.KioskService;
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
@RequestMapping("/kiosk")
@RequiredArgsConstructor
public class KioskController {

  private final KioskService kioskService;

  /**
   * 상품 분석 시작
   * - 고객이 "예" 버튼 클릭 시 호출
   * - AI로 상품 사진 촬영 및 분석
   * - MAIN_HALL 카메라로 영상 녹화 시작
   */
  @PostMapping("/analysis/start")
  public ResponseEntity<ResTemplate<AnalysisStartResponse>> startAnalysis(
      @RequestBody AnalysisStartRequest request
  ) {
    log.info("상품 분석 시작 요청: storeId={}", request.getStoreId());

    AnalysisStartResponse response = kioskService.startAnalysis(request.getStoreId());

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "상품 분석이 완료되었습니다.",
        response
    ));
  }

  /**
   * 결제 처리
   * - 고객이 "결제하기" 버튼 클릭 시 호출
   * - AI 인식 결과와 고객 입력 비교
   * - 불일치 시 MISMATCH 이벤트 생성
   * - 영상 녹화 종료 및 clipUrl 저장
   */
  @PostMapping("/payment")
  public ResponseEntity<ResTemplate<PaymentResponse>> processPayment(
      @RequestBody PaymentRequest request
  ) {
    log.info("결제 처리 요청: analysisSessionId={}", request.getAnalysisSessionId());

    PaymentResponse response = kioskService.processPayment(request);

    String message = response.isHasMismatch()
        ? "상품 불일치가 감지되었습니다."
        : "결제가 완료되었습니다.";

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        message,
        response
    ));
  }
}
