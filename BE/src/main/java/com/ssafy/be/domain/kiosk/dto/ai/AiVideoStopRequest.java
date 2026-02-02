package com.ssafy.be.domain.kiosk.dto.ai;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class AiVideoStopRequest {
    private String sessionId;  // analysisSessionId
    private String storeSessionId;  // storeSessionId
    private boolean hasMismatch;

    public static AiVideoStopRequest stop(String sessionId, String storeSessionId, boolean hasMismatch) {
        return AiVideoStopRequest.builder()
                .sessionId(sessionId)
                .storeSessionId(storeSessionId)
                .hasMismatch(hasMismatch)
                .build();
    }
}
