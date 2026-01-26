package com.ssafy.be.domain.auth.dto.response;

import com.ssafy.be.domain.user.entity.User;
import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class SignupResponse {

  private String accessToken;
  private String refreshToken;
  private String email;
  private String name;
  private Long mainStoreId;

  public static SignupResponse of(User user, String accessToken, String refreshToken) {
    return SignupResponse.builder()
        .email(user.getEmail())
        .name(user.getName())
        .mainStoreId(user.getMainStore() == null ? null : user.getMainStore().getStoreId())
        .accessToken(accessToken)
        .refreshToken(refreshToken)
        .build();
  }
}
