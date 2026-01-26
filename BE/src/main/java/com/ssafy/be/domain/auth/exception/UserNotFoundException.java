package com.ssafy.be.domain.auth.exception;

import com.ssafy.be.global.error.exception.NotFoundGroupException;

public class UserNotFoundException extends NotFoundGroupException {

  public UserNotFoundException(String message) {
    super(message);
  }

  public UserNotFoundException() {
    super("회원을 찾을 수 없습니다.");
  }
}
