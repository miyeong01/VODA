package com.ssafy.be.domain.store.exception;

import com.ssafy.be.global.error.exception.TimeoutGroupException;

public class TTSTimeoutException extends TimeoutGroupException {

  public TTSTimeoutException() {
    super("TTS 생성 대기 시간이 초과되었습니다. 잠시 후 다시 시도해주세요.");
  }

  public TTSTimeoutException(String message) {
    super(message);
  }
}
