package com.ssafy.be.global.s3.exception;

import com.ssafy.be.global.error.exception.InvalidGroupException;

public class S3InvalidFileTypeException extends InvalidGroupException {

  public S3InvalidFileTypeException(String message) {
    super(message);
  }
}
