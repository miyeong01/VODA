package com.ssafy.be.domain.event.exception;

public class EventNotFoundException extends RuntimeException {

  public EventNotFoundException() {
    super("요청하신 사건을 찾을 수 없습니다.");
  }

  public EventNotFoundException(String message) {
    super(message);
  }
}
