package com.ssafy.be.domain.openvidu.controller;

import com.ssafy.be.domain.openvidu.service.OpenViduService;
import com.ssafy.be.global.common.ResTemplate;
import com.ssafy.be.domain.openvidu.dto.ConnectionResponse;

import io.openvidu.java.client.OpenViduHttpException;
import io.openvidu.java.client.OpenViduJavaClientException;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/sessions")
@RequiredArgsConstructor
public class OpenViduController {

    private final OpenViduService openViduService;

    /**
     * [Auth]
     * 세션에 접속하고 토큰을 발급받습니다.
     *
     * @param sessionId 접속할 세션 ID
     * @return ConnectionResponse (token)
     * @throws OpenViduJavaClientException OpenVidu 클라이언트 예외
     * @throws OpenViduHttpException OpenVidu HTTP 예외
     */
    @PostMapping("/{sessionId}/connections")
    public ResponseEntity<ResTemplate<ConnectionResponse>> initializeSessionAndGetToken(@PathVariable("sessionId") String sessionId)
            throws OpenViduJavaClientException, OpenViduHttpException {

        // TODO: Spring Security를 사용하여 인증된 사용자만 접근 가능하도록 해야한다
        // 예: @PreAuthorize("hasRole('STORE_OWNER')")

        String token = openViduService.initializeSessionAndGetToken(sessionId);
        ConnectionResponse response = new ConnectionResponse(token);

        return ResponseEntity.ok(ResTemplate.success(HttpStatus.OK, "토큰이 성공적으로 발급되었습니다.", response));
    }
}
