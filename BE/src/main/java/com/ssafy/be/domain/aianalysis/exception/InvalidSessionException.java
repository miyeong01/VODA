package com.ssafy.be.domain.aianalysis.exception;

import com.ssafy.be.global.error.exception.NotFoundGroupException;

public class InvalidSessionException extends NotFoundGroupException {

  public InvalidSessionException() {
    super("세션 ID에 해당하는 점포를 찾을 수 없습니다.");
  }

  public InvalidSessionException(String sessionId) {
    super("세션 ID에 해당하는 점포를 찾을 수 없습니다: " + sessionId);
  }
}
