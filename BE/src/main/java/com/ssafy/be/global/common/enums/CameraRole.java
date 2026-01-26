package com.ssafy.be.global.common.enums;

import lombok.Getter;
import lombok.RequiredArgsConstructor;

@Getter
@RequiredArgsConstructor
public enum CameraRole {
	KIOSK("키오스크"),
	MAIN_HALL("매장 전체");
	private final String description;
}
