package com.ssafy.be.global.common.enums;

import lombok.Getter;
import lombok.RequiredArgsConstructor;

@Getter
@RequiredArgsConstructor
public enum EventType {
	THEFT("절도"),
	MISMATCH("불일치");

	private final String description;
}
