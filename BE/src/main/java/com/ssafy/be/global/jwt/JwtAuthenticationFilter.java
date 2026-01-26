package com.ssafy.be.global.jwt;

import com.ssafy.be.global.error.exception.AuthGroupException;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Collections;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j; // 로그를 위해 추가
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.authentication.WebAuthenticationDetailsSource;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.HandlerExceptionResolver;

@Slf4j // 로그 사용
@Component
public class JwtAuthenticationFilter extends OncePerRequestFilter {

  private final JwtTokenProvider jwtTokenProvider;
  private final HandlerExceptionResolver resolver;

  public JwtAuthenticationFilter(
      JwtTokenProvider jwtTokenProvider,
      @Qualifier("handlerExceptionResolver") HandlerExceptionResolver resolver) {
    this.jwtTokenProvider = jwtTokenProvider;
    this.resolver = resolver;
  }

  // /auth 로 시작하는 요청은 필터를 거치지 않고 바로 통과
  @Override
  protected boolean shouldNotFilter(HttpServletRequest request) throws ServletException {
    String path = request.getServletPath();
    // [시니어 팁] ws(웹소켓), sessions(OpenVidu) 등 인증이 필요 없는 경로는 아예 필터를 안 타게 하는 게 성능상 좋습니다.
    return path.startsWith("/auth/") || path.startsWith("/ws") || path.startsWith("/sessions");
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

      // 5. 성공 시 다음 필터로 진행
      filterChain.doFilter(request, response);

    } catch (AuthGroupException e) {
      log.warn("JWT 인증 실패: {}", e.getMessage());
      resolver.resolveException(request, response, null, e);

    } catch (Exception e) {
      // [핵심 수정] 토큰이 잘못되어도 에러를 던지지 않고, 로그만 찍고 넘어갑니다.
      // 이렇게 해야 SecurityConfig의 .permitAll() 설정이 작동합니다.
      log.warn("필터 내 예상치 못한 에러: {}", e.getMessage());
    }
  }

  private String resolveToken(HttpServletRequest request) {
    String bearerToken = request.getHeader("Authorization");
    if (StringUtils.hasText(bearerToken) && bearerToken.startsWith("Bearer ")) {
      return bearerToken.substring(7);
    }
    return null;
  }
}