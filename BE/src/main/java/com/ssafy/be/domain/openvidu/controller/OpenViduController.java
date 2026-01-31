package com.ssafy.be.domain.openvidu.controller;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.repository.StoreRepository;
import com.ssafy.be.domain.openvidu.service.OpenViduService;
import com.ssafy.be.domain.openvidu.dto.ConnectionResponse;

import com.ssafy.be.global.common.template.ResTemplate;
import io.openvidu.java.client.OpenViduHttpException;
import io.openvidu.java.client.OpenViduJavaClientException;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/sessions")
@RequiredArgsConstructor
public class OpenViduController {

    private final OpenViduService openViduService;
    private final StoreRepository storeRepository;

    /**
     * [Auth]
     * 세션에 접속하고 토큰을 발급받습니다.
     *
     * @param sessionId 접속할 세션 ID
     * @param params Request body containing "role" (KIOSK, MAIN_HALL, or UNKNOWN)
     * @return ConnectionResponse (token)
     * @throws OpenViduJavaClientException OpenVidu 클라이언트 예외
     * @throws OpenViduHttpException OpenVidu HTTP 예외
     */
    @PostMapping("/{sessionId}/connections")
    public ResTemplate<ConnectionResponse> initializeSessionAndGetToken(
            @PathVariable("sessionId") String sessionId,
            @RequestBody Map<String, String> params)
            throws OpenViduJavaClientException, OpenViduHttpException {

        // TODO: Spring Security를 사용하여 인증된 사용자만 접근 가능하도록 해야한다
        // 예: @PreAuthorize("hasRole('STORE_OWNER')")

        String cameraRole = params.getOrDefault("role", "UNKNOWN");
        String token = openViduService.initializeSessionAndGetToken(sessionId, cameraRole);
        ConnectionResponse response = new ConnectionResponse(token);

        return ResTemplate.success(HttpStatus.OK, "토큰이 성공적으로 발급되었습니다.", response);
    }

    /**
     * [AI]
     * 매장 ID로 현재 활성화된 세션 ID를 조회합니다.
     * @param storeId 매장 ID
     * @return sessionId
     */
    @GetMapping
    public ResTemplate<Map<String, String>> getSessionId(@RequestParam Long storeId) {
        Store store = storeRepository.findById(storeId)
                .orElseThrow(() -> new IllegalArgumentException("해당 점포를 찾을 수 없습니다. storeId=" + storeId));
        
        String sessionId = store.getSessionId();
        return ResTemplate.success(HttpStatus.OK, "세션 ID 조회 성공", Map.of("sessionId", sessionId));
    }
}
