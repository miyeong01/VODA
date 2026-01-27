package com.ssafy.be.global.common;

import lombok.Getter;
import org.springframework.http.HttpStatus;

@Getter
public class ResTemplate<T> {
  private final int statusCode;
  private final String message;
  private final T data;

  private ResTemplate(HttpStatus httpStatus, String message, T data) {
    this.statusCode = httpStatus.value();
    this.message = message;
    this.data = data;
  }

  public static <T> ResTemplate<T> success(HttpStatus httpStatus, String message, T data) {
    return new ResTemplate<>(httpStatus, message, data);
  }
}
