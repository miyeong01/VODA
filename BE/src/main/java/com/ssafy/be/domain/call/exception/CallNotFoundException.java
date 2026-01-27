package com.ssafy.be.domain.call.exception;

import com.ssafy.be.global.error.exception.NotFoundGroupException;

public class CallNotFoundException extends NotFoundGroupException {

  public CallNotFoundException() { super("유효하지 않은 통화 세션입니다."); }

  public CallNotFoundException(String message) {
    super(message);
  }
}
