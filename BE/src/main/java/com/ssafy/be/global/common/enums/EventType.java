package com.ssafy.be.global.common.enums;

import com.fasterxml.jackson.annotation.JsonCreator;

public enum EventType {
    THEFT, MISMATCH, LONGTERM;

  // FE가 ALL을 보내면 null로 인식
  @JsonCreator
  public static EventType from(String value) {
    if (value == null || value.equalsIgnoreCase("ALL") || value.isEmpty()) {
      return null;
    }
    return EventType.valueOf(value.toUpperCase());
  }
}
