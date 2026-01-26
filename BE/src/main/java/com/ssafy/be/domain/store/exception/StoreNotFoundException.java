package com.ssafy.be.domain.store.exception;

import com.ssafy.be.global.error.exception.NotFoundGroupException;

public class StoreNotFoundException extends NotFoundGroupException {

  public StoreNotFoundException() {
    super("요청하신 점포를 찾을 수 없습니다.");
  }

  public StoreNotFoundException(String message) {
    super(message);
  }
}
