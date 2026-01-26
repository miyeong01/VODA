package com.ssafy.be.domain.store.exception;

public class TTSGenerationException extends RuntimeException {

  public TTSGenerationException() {
    super("TTS 생성 중 오류가 발생했습니다.");
  }

  public TTSGenerationException(String message) {
    super(message);
  }
}
