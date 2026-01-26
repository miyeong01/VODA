package com.ssafy.be.domain.store.exception;

public class StoreAccessDeniedException extends RuntimeException {

  public StoreAccessDeniedException() {
    super("해당 점포에 대한 접근 권한이 없습니다.");
  }

  public StoreAccessDeniedException(String message) {
    super(message);
  }
}
