package com.ssafy.be.domain.call.exception;

import com.ssafy.be.global.error.exception.ConflictGroupException;

public class CallAlreadyExistsException extends ConflictGroupException {

  public CallAlreadyExistsException() { super("현재 다른 고객님과 통화 중입니다. 잠시 후 다시 시도해주세요.");}

  public CallAlreadyExistsException(String message) {
    super(message);
  }
}
