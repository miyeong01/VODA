package com.ssafy.be.domain.auth.dto.request;

import jakarta.validation.constraints.NotBlank;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class LogoutRequest {

  @NotBlank(message = "이메일은 필수입니다.")
  private String email;
}
