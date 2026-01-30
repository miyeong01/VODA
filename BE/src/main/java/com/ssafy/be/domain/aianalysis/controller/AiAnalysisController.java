package com.ssafy.be.domain.aianalysis.controller;

import com.ssafy.be.domain.aianalysis.dto.response.AiAnalysisSessionResponse;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.repository.StoreRepository;
import com.ssafy.be.global.common.template.ResTemplate;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@Slf4j
@RestController
@RequestMapping("/sessions")
@RequiredArgsConstructor
public class AiAnalysisController {

	private final StoreRepository storeRepository;

	/**
	 * AI 서버가 특정 점포의 세션 ID를 조회하기 위해 호출하는 API
	 * GET /sessions?storeId={storeId}
	 */
	@GetMapping
	public ResponseEntity<ResTemplate<AiAnalysisSessionResponse>> getSessionId(
		@RequestParam Long storeId
	) {
		Store store = storeRepository.findById(storeId)
			.orElseThrow(() -> new IllegalArgumentException("해당 점포를 찾을 수 없습니다. storeId=" + storeId));

		AiAnalysisSessionResponse response = AiAnalysisSessionResponse.builder()
			.sessionId(store.getSessionId())
			.build();

		return ResponseEntity.ok(ResTemplate.success(
			HttpStatus.OK,
			"세션 ID 조회가 완료되었습니다.",
			response
		));
	}
}
