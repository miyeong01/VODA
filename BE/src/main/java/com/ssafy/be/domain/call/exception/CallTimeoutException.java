package com.ssafy.be.domain.call.exception;

import com.ssafy.be.global.error.exception.TimeoutGroupException;

public class CallTimeoutException extends TimeoutGroupException {

  public CallTimeoutException() { super("점주님의 응답이 없어 연결이 종료되었습니다. 다시 호출해주세요."); }

  public CallTimeoutException(String message) {
    super(message);
  }
}
