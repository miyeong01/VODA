package com.ssafy.be.domain.kiosk.exception;

import com.ssafy.be.global.error.exception.InvalidGroupException;

public class AnalysisSessionExpiredException extends InvalidGroupException {

  public AnalysisSessionExpiredException() {
    super("분석 세션이 만료되었습니다.");
  }

  public AnalysisSessionExpiredException(String sessionId) {
    super("분석 세션이 만료되었습니다: " + sessionId);
  }
}
