package com.ssafy.be.domain.kiosk.interceptor;

import com.ssafy.be.domain.kiosk.entity.Kiosk;
import com.ssafy.be.domain.kiosk.exception.KioskAuthenticationException;
import com.ssafy.be.domain.kiosk.repository.KioskRepository;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

@Slf4j
@Component
@RequiredArgsConstructor
public class KioskInterceptor implements HandlerInterceptor {

    private final KioskRepository kioskRepository;

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) {
        // 프리플라이트 요청 통과
        if (request.getMethod().equals("OPTIONS")) {
            return true;
        }

        // 1. 헤더에서 시리얼 추출
        String serial = request.getHeader("X-Kiosk-Serial");

        if (serial == null || serial.isEmpty()) {
            log.warn("Kiosk 인터셉터 - 인증 실패: 헤더 없음");
            throw new KioskAuthenticationException("키오스크 인증 정보가 없습니다.");
        }

        // 2. DB에서 해당 시리얼 조회
        Kiosk kiosk = kioskRepository.findBySerialNumber(serial)
                .orElseThrow(() -> {
                    log.warn("Kiosk 인터셉터 - 인증 실패: 등록되지 않은 시리얼 ({})", serial);
                    return new KioskAuthenticationException("등록되지 않은 키오스크입니다.");
                });

        // 3. StoreId 추출 및 요청 객체에 저장
        Long storeId = kiosk.getStore().getStoreId();
        request.setAttribute("storeId", storeId);
        
        log.info("Kiosk 인증 성공: serial={}, storeId={}", serial, storeId);
        return true;
    }
}
