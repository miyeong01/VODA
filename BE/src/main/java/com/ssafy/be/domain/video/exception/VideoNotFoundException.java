package com.ssafy.be.domain.video.exception;

public class VideoNotFoundException extends RuntimeException {

  public VideoNotFoundException() {
    super("요청하신 영상을 찾을 수 없습니다.");
  }

  public VideoNotFoundException(String message) {
    super(message);
  }
}
