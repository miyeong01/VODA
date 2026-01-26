package com.ssafy.be.domain.store.dto.request;

import jakarta.validation.constraints.NotBlank;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class StoreCreateRequest {

  @NotBlank(message = "점포명은 필수입니다.")
  private String name;

  @NotBlank(message = "점포 위치는 필수입니다.")
  private String location;
}
