package com.ssafy.be.global.s3.exception;

import com.ssafy.be.global.error.exception.InternalServerErrorGroupException;

public class S3ServiceException extends InternalServerErrorGroupException {

  public S3ServiceException(String message, Throwable cause) {
    super(message, cause);
  }
}
