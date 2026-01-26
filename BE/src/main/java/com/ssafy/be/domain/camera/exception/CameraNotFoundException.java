package com.ssafy.be.domain.camera.exception;

import com.ssafy.be.global.error.exception.NotFoundGroupException;

public class CameraNotFoundException extends NotFoundGroupException {

  public CameraNotFoundException() {
    super("해당 카메라를 찾을 수 없습니다.");
  }

  public CameraNotFoundException(String message) {
    super(message);
  }
}
