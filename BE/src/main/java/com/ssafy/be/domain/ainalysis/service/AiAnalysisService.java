package com.ssafy.be.domain.ainalysis.service;

import com.ssafy.be.domain.ainalysis.dto.request.AiAnalysisStartRequest;
import com.ssafy.be.domain.camera.entity.Camera;
import com.ssafy.be.domain.kiosk.dto.ai.AiProductAnalysisRequest;
import com.ssafy.be.domain.kiosk.dto.ai.AiProductAnalysisResponse;
import com.ssafy.be.domain.kiosk.dto.ai.AiVideoRecordRequest;
import com.ssafy.be.domain.kiosk.dto.ai.AiVideoRecordResponse;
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

import java.util.List;
import java.util.stream.Collectors;

@Slf4j
@Service
@RequiredArgsConstructor
public class AiAnalysisService {

	private final RestTemplate restTemplate;

	@Value("${ai.server.url}")
	private String aiServerUrl; // application.yml에서 가져옴

	/**
	 * AI 서버에 분석 시작 요청을 보냅니다.
	 * (비동기로 처리하면 사용자 응답 속도에 영향을 주지 않아 더 좋습니다 -> @Async 고려)
	 */
	public void startAnalysis(Store store, List<Camera> cameras) {
		// 1. 요청 URL 설정 (FastAPI 엔드포인트)
		String apiUrl = aiServerUrl + "/analysis/start";

		// 2. Request Body 생성
		// Store에서 sessionUuid를 꺼내고, Camera 리스트에서 Role 이름만 추출합니다.
		AiAnalysisStartRequest requestDto = AiAnalysisStartRequest.builder()
			.sessionId(store.getSessionUuid()) // [질문하신 부분] 여기서 꺼냅니다!
			.cameras(cameras.stream()
				.map(camera -> camera.getRole().name()) // "KIOSK", "MAIN_HALL"
				.collect(Collectors.toList()))
			.build();

		// 3. Header 설정
		HttpHeaders headers = new HttpHeaders();
		headers.setContentType(MediaType.APPLICATION_JSON);

		// 4. HTTP Entity 생성
		HttpEntity<AiAnalysisStartRequest> requestEntity = new HttpEntity<>(requestDto, headers);

		// 5. POST 요청 전송
		try {
			log.info("AI 서버로 분석 요청 전송: URL={}, SessionID={}", apiUrl, store.getSessionUuid());
			restTemplate.postForObject(apiUrl, requestEntity, String.class);
			log.info("AI 서버 분석 요청 성공");
		} catch (Exception e) {
			// AI 서버가 죽어있어도 점포 등록 자체는 성공해야 하므로 에러를 로그만 찍고 넘어갑니다.
			// 필요하다면 나중에 재시도(Retry) 로직을 추가할 수 있습니다.
			log.error("AI 서버 통신 실패: {}", e.getMessage());
		}
	}

	/**
	 * AI 서버에 상품 인식 요청 (KIOSK 카메라로 사진 촬영 및 분석)
	 */
	public AiProductAnalysisResponse analyzeProducts(String sessionId) {
		String apiUrl = aiServerUrl + "/kiosk/analyze";

		AiProductAnalysisRequest requestDto = AiProductAnalysisRequest.builder()
			.sessionId(sessionId)
			.cameraRole(CameraRole.KIOSK.name())
			.build();

		HttpHeaders headers = new HttpHeaders();
		headers.setContentType(MediaType.APPLICATION_JSON);
		HttpEntity<AiProductAnalysisRequest> requestEntity = new HttpEntity<>(requestDto, headers);

		try {
			log.info("AI 서버로 상품 분석 요청: sessionId={}", sessionId);
			AiProductAnalysisResponse response = restTemplate.postForObject(
				apiUrl, requestEntity, AiProductAnalysisResponse.class);
			log.info("AI 상품 분석 완료: items={}", response != null ? response.getItems().size() : 0);
			return response;
		} catch (Exception e) {
			log.error("AI 상품 분석 실패: {}", e.getMessage());
			throw new RuntimeException("AI 서버 통신 실패", e);
		}
	}

	/**
	 * AI 서버에 영상 녹화 시작 요청 (MAIN_HALL 카메라)
	 */
	public void startVideoRecording(String sessionId) {
		String apiUrl = aiServerUrl + "/video/record";

		AiVideoRecordRequest requestDto = AiVideoRecordRequest.start(sessionId, CameraRole.MAIN_HALL.name());

		HttpHeaders headers = new HttpHeaders();
		headers.setContentType(MediaType.APPLICATION_JSON);
		HttpEntity<AiVideoRecordRequest> requestEntity = new HttpEntity<>(requestDto, headers);

		try {
			log.info("AI 서버로 영상 녹화 시작 요청: sessionId={}", sessionId);
			restTemplate.postForObject(apiUrl, requestEntity, String.class);
			log.info("영상 녹화 시작 완료");
		} catch (Exception e) {
			log.error("영상 녹화 시작 실패: {}", e.getMessage());
			// 영상 녹화 실패해도 분석은 진행
		}
	}

	/**
	 * AI 서버에 영상 녹화 종료 요청 (MAIN_HALL 카메라)
	 * @return clipUrl 녹화된 영상 URL
	 */
	public String stopVideoRecording(String sessionId) {
		String apiUrl = aiServerUrl + "/video/record";

		AiVideoRecordRequest requestDto = AiVideoRecordRequest.stop(sessionId, CameraRole.MAIN_HALL.name());

		HttpHeaders headers = new HttpHeaders();
		headers.setContentType(MediaType.APPLICATION_JSON);
		HttpEntity<AiVideoRecordRequest> requestEntity = new HttpEntity<>(requestDto, headers);

		try {
			log.info("AI 서버로 영상 녹화 종료 요청: sessionId={}", sessionId);
			AiVideoRecordResponse response = restTemplate.postForObject(
				apiUrl, requestEntity, AiVideoRecordResponse.class);
			String clipUrl = response != null ? response.getClipUrl() : null;
			log.info("영상 녹화 종료 완료: clipUrl={}", clipUrl);
			return clipUrl;
		} catch (Exception e) {
			log.error("영상 녹화 종료 실패: {}", e.getMessage());
			return null;
		}
	}
}