package com.ssafy.be.global.s3.exception;

import com.ssafy.be.global.error.exception.NotFoundGroupException;

public class S3FileNotFoundException extends NotFoundGroupException {

  public S3FileNotFoundException(String message) {
    super(message);
  }
}
