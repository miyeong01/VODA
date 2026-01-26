package com.ssafy.be.domain.auth.controller;

import com.ssafy.be.domain.auth.dto.request.LoginRequest;
import com.ssafy.be.domain.auth.dto.request.LogoutRequest;
import com.ssafy.be.domain.auth.dto.request.SignupRequest;
import com.ssafy.be.domain.auth.dto.request.TokenRefreshRequest;
import com.ssafy.be.domain.auth.dto.response.SignupResponse;
import com.ssafy.be.domain.auth.dto.response.TokenRefreshResponse;
import com.ssafy.be.domain.auth.service.AuthService;
import com.ssafy.be.global.common.template.ResTemplate;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/auth")
@RequiredArgsConstructor
public class AuthController {

  private final AuthService authService;

  @PostMapping("/signup")
  public ResTemplate<SignupResponse> signup(@RequestBody @Valid SignupRequest request) {
    SignupResponse response = authService.signup(request);
    return ResTemplate.success(HttpStatus.OK, "회원가입 성공", response);
  }

  @PostMapping("/login")
  public ResTemplate<SignupResponse> login(@RequestBody @Valid LoginRequest request) {
    SignupResponse response = authService.login(request);
    return ResTemplate.success(HttpStatus.OK, "로그인 성공", response);
  }

  @PostMapping("/logout")
  public ResTemplate<Void> logout(@RequestBody @Valid LogoutRequest request) {
    authService.logout(request.getEmail());
    return ResTemplate.success(HttpStatus.OK, "로그아웃 성공");
  }

  @GetMapping("/check-email")
  public ResTemplate<Void> checkEmail(@RequestParam String email) {
    authService.checkEmail(email);
    return ResTemplate.success(HttpStatus.OK, "사용 가능한 이메일입니다.");
  }

  @PostMapping("/refresh")
  public ResTemplate<TokenRefreshResponse> refresh(@RequestBody @Valid TokenRefreshRequest request) {
    TokenRefreshResponse response = authService.reissue(request);
    return ResTemplate.success(HttpStatus.OK, "토큰 재발급 성공", response);
  }
}
