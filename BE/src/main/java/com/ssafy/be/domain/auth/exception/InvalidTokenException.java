package com.ssafy.be.domain.auth.exception;

import com.ssafy.be.global.error.exception.AuthGroupException;

public class InvalidTokenException extends AuthGroupException {

  public InvalidTokenException() {
    super("유효하지 않은 토큰입니다. 다시 로그인해주세요.");
  }

  public InvalidTokenException(String message) { super(message); }
}
