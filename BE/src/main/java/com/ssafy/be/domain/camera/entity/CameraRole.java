package com.ssafy.be.domain.camera.entity;

import lombok.AllArgsConstructor;
import lombok.Getter;

@Getter
@AllArgsConstructor
public enum CameraRole {
  KIOSK("키오스크"),      // description = "키오스크"
  MAIN_HALL("매장 전체"); // description = "매장 전체"

  private final String description;
}