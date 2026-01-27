package com.ssafy.be.global.common.enums;

import com.fasterxml.jackson.annotation.JsonCreator;

public enum EventCategory {
    THEFT, MISMATCH, LONGTERM;

  // FE가 ALL을 보내면 null로 인식
  @JsonCreator
  public static EventCategory from(String value) {
    if (value == null || value.equalsIgnoreCase("ALL") || value.isEmpty()) {
      return null;
    }
    return EventCategory.valueOf(value.toUpperCase());
  }
}
