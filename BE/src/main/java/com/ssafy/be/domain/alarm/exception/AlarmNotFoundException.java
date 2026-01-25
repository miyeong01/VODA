package com.ssafy.be.domain.alarm.exception;

public class AlarmNotFoundException extends RuntimeException {

  public AlarmNotFoundException() {
    super("존재하지 않는 알림입니다.");
  }

  public AlarmNotFoundException(String message) {
    super(message);
  }
}