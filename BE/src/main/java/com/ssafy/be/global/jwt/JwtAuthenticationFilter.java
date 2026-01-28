package com.ssafy.be.global.jwt;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Collections;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j; // 로그를 위해 추가
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.authentication.WebAuthenticationDetailsSource;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

@Slf4j // 로그 사용
@Component
@RequiredArgsConstructor
public class JwtAuthenticationFilter extends OncePerRequestFilter {

  private final JwtTokenProvider jwtTokenProvider;

  // /auth 로 시작하는 요청은 필터를 거치지 않고 바로 통과
  @Override
  protected boolean shouldNotFilter(HttpServletRequest request) throws ServletException {
    String path = request.getServletPath();
    // [시니어 팁] ws(웹소켓), sessions(OpenVidu) 등 인증이 필요 없는 경로는 아예 필터를 안 타게 하는 게 성능상 좋습니다.
    return path.startsWith("/auth/")
        || path.startsWith("/api/auth")
        || path.startsWith("/ws")
        || path.startsWith("/api/ws")
        || path.startsWith("/sessions")
        || path.startsWith("/api/sessions")
        || path.startsWith("/kiosk/")
        || path.startsWith("/ai/")
        || path.startsWith("/api/ai/");
        || path.startsWith("/calls/request")
        || path.startsWith("/api/calls/request")
        || path.startsWith("/calls/end")
        || path.startsWith("/api/calls/end")
        || path.startsWith("/kiosk")
        || path.startsWith("/api/kiosk");
  }

  @Override
  protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
      FilterChain filterChain) throws ServletException, IOException {

    try {
      // 1. 요청 헤더에서 토큰 추출
      String token = resolveToken(request);

      // 2. 토큰 유효성 검사 (try-catch로 감싸서 예외가 나도 필터가 멈추지 않게 함)
      if (StringUtils.hasText(token) && jwtTokenProvider.validateToken(token)) {
        Long userId = jwtTokenProvider.getUserId(token);

        // 3. 인증 객체 생성
        UsernamePasswordAuthenticationToken authentication = new UsernamePasswordAuthenticationToken(
            userId, null, Collections.emptyList());

        authentication.setDetails(new WebAuthenticationDetailsSource().buildDetails(request));

        // 4. SecurityContext에 인증 정보 저장
        SecurityContextHolder.getContext().setAuthentication(authentication);
      }
    } catch (Exception e) {
      // [핵심 수정] 토큰이 잘못되어도 에러를 던지지 않고, 로그만 찍고 넘어갑니다.
      // 이렇게 해야 SecurityConfig의 .permitAll() 설정이 작동합니다.
      log.warn("JWT validation failed: {}", e.getMessage());
    }

    // 5. 다음 필터로 진행 (여기가 실행되어야 403이 안 뜸)
    filterChain.doFilter(request, response);
  }

  private String resolveToken(HttpServletRequest request) {
    String bearerToken = request.getHeader("Authorization");
    if (StringUtils.hasText(bearerToken) && bearerToken.startsWith("Bearer ")) {
      return bearerToken.substring(7);
    }
    return null;
  }
}
