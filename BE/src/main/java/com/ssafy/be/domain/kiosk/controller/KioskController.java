package com.ssafy.be.domain.kiosk.controller;

import com.ssafy.be.domain.event.dto.request.ErrorReportRequest;
import com.ssafy.be.domain.event.service.EventService;
import com.ssafy.be.domain.kiosk.dto.request.AnalysisStartRequest;
import com.ssafy.be.domain.kiosk.dto.request.PaymentConfirmRequest;
import com.ssafy.be.domain.kiosk.dto.request.PaymentRequest;
import com.ssafy.be.domain.kiosk.dto.response.AnalysisStartResponse;
import com.ssafy.be.domain.kiosk.dto.response.PaymentConfirmResponse;
import com.ssafy.be.domain.kiosk.dto.response.PaymentResponse;
import com.ssafy.be.domain.kiosk.dto.response.ProductSearchResponse;
import com.ssafy.be.domain.kiosk.service.KioskService;
import com.ssafy.be.global.common.template.ResTemplate;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestAttribute;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@Slf4j
@RestController
@RequestMapping("/kiosk")
@RequiredArgsConstructor
public class KioskController {

  private final KioskService kioskService;
  private final EventService eventService;

  /**
   * 상품 분석 시작
   * - 고객이 '예' 버튼 클릭 시 호출
   * - AI로 상품 사진 촬영 및 분석 시작
   */
  @PostMapping("/{storeId}/analysis/start")
  public ResponseEntity<ResTemplate<AnalysisStartResponse>> startAnalysis(
      @org.springframework.web.bind.annotation.PathVariable Long storeId
  ) {
    log.info("상품 분석 시작 요청: storeId={}", storeId);

    AnalysisStartResponse response = kioskService.startAnalysis(storeId);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "상품 분석을 시작합니다",
        response
    ));
  }

  /**
   * 상품 검색
   * 키워드로 상품 검색 - Slice 기반 페이징
   */
  @GetMapping("/items/search")
  public ResponseEntity<ResTemplate<ProductSearchResponse>> searchProducts(
      @RequestParam String keyword,
      @RequestParam(defaultValue = "0") int page,
      @RequestParam(defaultValue = "10") int size
  ) {
    log.info("상품 검색 요청: keyword={}, page={}, size={}", keyword, page, size);

    ProductSearchResponse response = kioskService.searchProducts(keyword, page, size);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "상품 검색이 완료되었습니다.",
        response
    ));
  }

  /**
   * 결제하기 - 불일치 여부 확인
   * - 고객이 '결제하기' 버튼 클릭 시 호출
   * - AI 인식 결과와 고객 입력 비교
   * - Event 저장 X 결제확인에서 저장, AnalysisSession에만 저장
   */
  @PostMapping("/{analysisSessionId}/payment")
  public ResponseEntity<ResTemplate<PaymentResponse>> processPayment(
      @org.springframework.web.bind.annotation.PathVariable String analysisSessionId,
      @RequestBody PaymentRequest request
  ) {
    log.info("결제하기 요청: analysisSessionId={}", analysisSessionId);

    // analysisSessionId를 Service에 전달
    PaymentResponse response = kioskService.processPayment(analysisSessionId, request);

    String message = response.isHasMismatch()
        ? "상품 불일치가 감지되었습니다. 결제확인을 진행해주세요."
        : "결제가 완료되었습니다.";

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        message,
        response
    ));
  }

  /**
   * 결제 종료 - 영상 녹화 종료 요청
   * - 결제 완료 후 호출
   * - AI 서버로 녹화 중단 명령 전송
   */
  @PostMapping("/{analysisSessionId}/payment/end")
  public ResponseEntity<ResTemplate<Void>> completePayment(
      @org.springframework.web.bind.annotation.PathVariable String analysisSessionId,
      @RequestBody com.ssafy.be.domain.kiosk.dto.request.PaymentEndRequest request
  ) {
    log.info("결제 종료 요청: analysisSessionId={}, hasMismatch={}", analysisSessionId, request.getHasMismatch());

    kioskService.completePayment(analysisSessionId, request.getHasMismatch());

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "결제 종료 요청이 확인되었습니다."
    ));
  }

  /**
   * 결제 취소 (뒤로가기) - AI 절도 탐지 재개
   * - 고객이 결제 화면에서 뒤로가기 버튼 클릭 시 호출
   * - AI 서버로 결제 취소 알림 전송 (AI 절도 탐지 재개)
   */
  @PostMapping("/{analysisSessionId}/payment/cancel")
  public ResponseEntity<ResTemplate<Void>> cancelPayment(
      @org.springframework.web.bind.annotation.PathVariable String analysisSessionId
  ) {
    log.info("결제 취소 요청: analysisSessionId={}", analysisSessionId);

    kioskService.cancelPayment(analysisSessionId);

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "결제가 취소되었습니다."
    ));
  }

  /**
   * 오류신고
   * - Kiosk에서 THEFT 알림 수신 후 오류신고 시 호출
   */
  @PostMapping("/events/{eventId}/error-report")
  public ResponseEntity<ResTemplate<Void>> reportError(
      @PathVariable Long eventId,
      @RequestBody ErrorReportRequest request
  ) {
    log.info("오류신고 요청: eventId={}, errorCheck={}, errorComment={}",
        eventId, request.getErrorCheck(), request.getErrorComment());

    eventService.reportError(eventId, request.getErrorCheck(), request.getErrorComment());

    return ResponseEntity.ok(ResTemplate.success(
        HttpStatus.OK,
        "오류신고가 접수되었습니다."
    ));
  }
}
