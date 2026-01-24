package com.ssafy.be.domain.camera.exception;

public class CameraNotFoundException extends RuntimeException {

  public CameraNotFoundException() {
    super("해당 카메라를 찾을 수 없습니다.");
  }

  public CameraNotFoundException(String message) {
    super(message);
  }
}
