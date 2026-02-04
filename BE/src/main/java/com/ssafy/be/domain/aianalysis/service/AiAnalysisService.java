package com.ssafy.be.domain.aianalysis.service;

import com.ssafy.be.domain.aianalysis.dto.request.AiAnalysisStartRequest;
import com.ssafy.be.domain.camera.entity.Camera;
import com.ssafy.be.domain.kiosk.dto.ai.AiProductAnalysisRequest;
import com.ssafy.be.domain.kiosk.dto.ai.AiProductAnalysisResponse;
import com.ssafy.be.domain.kiosk.dto.ai.AiVideoStopRequest;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.global.common.enums.CameraRole;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Slf4j
@Service
@RequiredArgsConstructor
public class AiAnalysisService {

	private final RestTemplate restTemplate;

	@Value("${ai.server.url}")
	private String aiServerUrl; // application.yml에서 가져옴

	/**
	 * AI 서버에 상품 인식 요청 및 영상 녹화 시작 (KIOSK, MAIN_HALL 카메라)
	 * 1. KIOSK 카메라로 사진 촬영 및 상품 분석
	 * 2. KIOSK, MAIN_HALL 카메라 영상 녹화 시작
	 */
	public AiProductAnalysisResponse analyzeProducts(String sessionId, String storeSessionId) {
		String apiUrl = aiServerUrl + "/kiosk/analyze";

		List<String> cameraRoles = Arrays.asList(
				CameraRole.KIOSK.name(),
				CameraRole.MAIN_HALL.name());

		AiProductAnalysisRequest requestDto = AiProductAnalysisRequest.builder()
				.sessionId(sessionId)
				.storeSessionId(storeSessionId)
				.cameraRoles(cameraRoles)
				.build();

		HttpHeaders headers = new HttpHeaders();
		headers.setContentType(MediaType.APPLICATION_JSON);
		HttpEntity<AiProductAnalysisRequest> requestEntity = new HttpEntity<>(requestDto, headers);

		try {
			log.info("AI 서버로 상품 분석 및 녹화 시작 요청: sessionId={}, storeSessionId={}, cameras={}", sessionId, storeSessionId, cameraRoles);
			AiProductAnalysisResponse response = restTemplate.postForObject(
					apiUrl, requestEntity, AiProductAnalysisResponse.class);
			log.info("AI 상품 분석 및 녹화 시작 완료: items={}", response != null ? response.getItems().size() : 0);
			return response;
		} catch (Exception e) {
			log.warn("AI 서버 통신 실패 (빈 결과 반환): {}", e.getMessage());
			return new AiProductAnalysisResponse(List.of());
		}
	}

	/**
	 * AI 서버에 영상 녹화 종료 요청 (KIOSK, MAIN_HALL 카메라)
	 * 녹화 종료 명령만 전송하고 영상 URL은 FastAPI가 S3 업로드 완료 후
	 * /ai/events/mismatch/end 콜백으로 전달합니다.
	 */
	public void stopVideoRecording(String sessionId, String storeSessionId, boolean hasMismatch) {
		// AI Server Spec: POST /kiosk/stop
		// Body: { "sessionId": "...", "hasMismatch": ... }
		String apiUrl = aiServerUrl + "/kiosk/stop";

		AiVideoStopRequest requestDto = AiVideoStopRequest.stop(sessionId, storeSessionId, hasMismatch);

		HttpHeaders headers = new HttpHeaders();
		headers.setContentType(MediaType.APPLICATION_JSON);
		HttpEntity<AiVideoStopRequest> requestEntity = new HttpEntity<>(requestDto, headers);

		try {
			log.info("AI 서버로 영상 녹화 종료 요청: url={}, sessionId={}, storeSessionId={}, hasMismatch={}", 
					apiUrl, sessionId, storeSessionId, hasMismatch);
			restTemplate.postForObject(apiUrl, requestEntity, String.class);
			log.info("영상 녹화 종료 명령 전송 완료");
		} catch (Exception e) {
			log.error("영상 녹화 종료 요청 실패: {}", e.getMessage());
			// 비즈니스 로직에 영향을 주지 않도록 예외를 던지지 않고 로그만 남김
		}
	}

	/**
	 * AI 서버에 결제 취소 요청 (뒤로가기 시 AI 절도 탐지 재개)
	 */
	public void cancelPayment(String storeSessionId) {
		// AI Server Spec: POST /kiosk/payment/cancel
		// Body: { "storeSessionId": "..." }
		String apiUrl = aiServerUrl + "/kiosk/payment/cancel";

		// Map으로 request body 생성
		Map<String, String> requestDto = new HashMap<>();
		requestDto.put("storeSessionId", storeSessionId);

		HttpHeaders headers = new HttpHeaders();
		headers.setContentType(MediaType.APPLICATION_JSON);
		HttpEntity<Map<String, String>> requestEntity = new HttpEntity<>(requestDto, headers);

		try {
			log.info("AI 서버로 결제 취소 요청: storeSessionId={}", storeSessionId);
			restTemplate.postForObject(apiUrl, requestEntity, String.class);
			log.info("✅ AI 절도 탐지 재개 완료");
		} catch (Exception e) {
			log.error("결제 취소 요청 실패: {}", e.getMessage());
			// 에러가 발생해도 비즈니스 로직에 영향을 주지 않도록 예외를 던지지 않음
		}
	}
}