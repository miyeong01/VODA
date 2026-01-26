package com.ssafy.be.domain.auth.exception;

import com.ssafy.be.global.error.exception.ConflictGroupException;

public class EmailDuplicateException extends ConflictGroupException {

  // 기본 메시지
  public EmailDuplicateException() {
    super("이미 사용 중인 이메일입니다.");
  }

  // 커스텀 메시지
  public EmailDuplicateException(String message) {
    super(message);
  }
}
