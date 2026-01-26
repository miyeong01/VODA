package com.ssafy.be.global.config;

import com.ssafy.be.global.jwt.JwtAuthenticationFilter;
import jakarta.annotation.PostConstruct;
import jakarta.servlet.DispatcherType;
import java.util.Collections;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.CorsConfigurationSource;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;

import java.util.Arrays;

@Configuration
@EnableWebSecurity
@RequiredArgsConstructor
public class SecurityConfig {

  private final JwtAuthenticationFilter jwtAuthenticationFilter;

  @PostConstruct
  public void setupSecurityContext() {
    // 비동기 스레드에서도 보안 컨텍스트(인증 정보)를 공유할 수 있도록 설정
    SecurityContextHolder.setStrategyName(SecurityContextHolder.MODE_INHERITABLETHREADLOCAL);
  }

  @Bean
  public BCryptPasswordEncoder passwordEncoder() {
    return new BCryptPasswordEncoder();
  }

  @Bean
  public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
    http
        // 1. CSRF 해제 (REST API이므로)
        .csrf(AbstractHttpConfigurer::disable)
        // 2. CORS 설정 연결 (아래 정의한 source 사용)
        .cors(cors -> cors.configurationSource(corsConfigurationSource()))
        // 3. 예외 처리 핸들러 설정
        .exceptionHandling(exception -> exception
            .authenticationEntryPoint((request, response, authException) -> {
              // 401: 토큰 없이 왔을 때
              response.setContentType("application/json;charset=UTF-8");
              response.setStatus(401);
              response.getWriter().write("{\"status\":401, \"message\":\"로그인이 필요합니다.\"}");
            })
            .accessDeniedHandler((request, response, accessException) -> {
              // 403: 권한 부족할 때
              response.setContentType("application/json;charset=UTF-8");
              response.setStatus(403);
              response.getWriter().write("{\"status\":403, \"message\":\"권한이 없습니다.\"}");
            })
        )
        // 4. 접근 권한 설정
        .authorizeHttpRequests(auth -> auth
            .requestMatchers(org.springframework.web.cors.CorsUtils::isPreFlightRequest).permitAll()
            .dispatcherTypeMatchers(DispatcherType.ASYNC).permitAll()
            .requestMatchers("/auth/**", "/api/auth/**",
                "/ws/**", "/api/ws/**",
                "/ws-stomp/**", "/api/ws-stomp/**",
                "/sessions/**", "/api/sessions/**").permitAll()
            .anyRequest().authenticated()
        )
        // 5. JWT 필터를 UsernamePasswordAuthenticationFilter 앞에 배치
        .addFilterBefore(jwtAuthenticationFilter, UsernamePasswordAuthenticationFilter.class);

    return http.build();
  }
        
  @Bean
  public CorsConfigurationSource corsConfigurationSource() {
    CorsConfiguration configuration = new CorsConfiguration();

    // 프론트엔드 도메인 허용
    // TODO: vercel 배포시 추가로 해당 주소도 CORS 허용

    configuration.setAllowedOrigins(Arrays.asList("http://localhost:3000",
        "http://localhost:3001",
        "https://vodaa.shop",
        "https://www.vodaa.shop",
        "https://ov.vodaa.shop",
        "https://owner.vodaa.shop",
        "https://kiosk.vodaa.shop"));
    configuration.setAllowedMethods(Arrays.asList("GET", "POST", "PUT", "DELETE", "OPTIONS"));
    configuration.setAllowedHeaders(Arrays.asList("*"));
    configuration.setAllowCredentials(true);
    configuration.setMaxAge(3600L);

    UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
    source.registerCorsConfiguration("/**", configuration);
    return source;
  }
}