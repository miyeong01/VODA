package com.ssafy.be.domain.kiosk.exception;

import com.ssafy.be.global.error.exception.NotFoundGroupException;

public class AnalysisSessionNotFoundException extends NotFoundGroupException {

  public AnalysisSessionNotFoundException() {
    super("분석 세션을 찾을 수 없습니다.");
  }

  public AnalysisSessionNotFoundException(String sessionId) {
    super("분석 세션을 찾을 수 없습니다: " + sessionId);
  }
}
