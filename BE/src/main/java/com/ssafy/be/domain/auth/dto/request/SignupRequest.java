package com.ssafy.be.domain.auth.dto.request;

import com.ssafy.be.domain.user.entity.User;
import jakarta.validation.constraints.AssertTrue;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class SignupRequest {
  @NotBlank(message = "이메일은 필수입니다.")
  @Email(message = "이메일 형식이 올바르지 않습니다.")
  private String email;

  @NotBlank(message = "비밀번호는 필수입니다.")
  @Pattern(regexp = "^(?=.*[A-Za-z])(?=.*\\d)(?=.*[@$!%*#?&])[A-Za-z\\d@$!%*#?&]{8,16}$",
      message = "비밀번호는 8자 이상, 16자 이하의 영문, 숫자 및 특수문자를 조합해야 합니다.")
  private String password;

  @NotBlank(message = "이름은 필수입니다.")
  private String name;

  @NotBlank(message = "전화번호는 필수입니다.")
  private String phoneNumber;

  @AssertTrue(message = "서비스 이용약관에 동의해야 합니다.")
  private boolean serviceAgree;

  @AssertTrue(message = "개인정보 처리방침에 동의해야 합니다.")
  private boolean personalInfoAgree;

  // DTO -> Entity 변환
  // 비밀번호는 암호화되어서 들어와야 하므로 매개변수로 받음
  public User toEntity(String encodedPassword) {
    return User.builder()
        .email(this.email)
        .password(encodedPassword)
        .name(this.name)
        .phoneNumber(this.phoneNumber)
        .serviceAgree(this.serviceAgree)
        .personalInfoAgree(this.personalInfoAgree)
        .build();
  }
}
