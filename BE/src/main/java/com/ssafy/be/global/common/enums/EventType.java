package com.ssafy.be.global.common.enums;

import com.fasterxml.jackson.annotation.JsonCreator;

public enum EventType {
    THEFT, MISMATCH, LONGTERM, NORMAL;

  // FE가 ALL을 보내면 null로 인식
  @JsonCreator
  public static EventType from(String value) {
    if (value == null || value.isEmpty()) {
      return null;
    }
    return EventType.valueOf(value.toUpperCase());
  }
}
