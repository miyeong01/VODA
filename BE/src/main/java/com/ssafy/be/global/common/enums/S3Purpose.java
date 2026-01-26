package com.ssafy.be.global.common.enums;

import lombok.Getter;
import lombok.RequiredArgsConstructor;

@Getter
@RequiredArgsConstructor
public enum S3Purpose {
  PROFILE("profile"),
  VOICE("voice"),
  CLIP("clip"),
  FULL("full");

  private final String path;
}
