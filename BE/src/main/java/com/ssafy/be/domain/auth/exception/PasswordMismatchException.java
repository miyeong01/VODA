package com.ssafy.be.domain.auth.exception;

import com.ssafy.be.global.error.exception.AuthGroupException;

public class PasswordMismatchException extends AuthGroupException {

  public PasswordMismatchException() {
    super("비밀번호가 일치하지 않습니다.");
  }
  public PasswordMismatchException(String message) {
    super(message);
  }
}
