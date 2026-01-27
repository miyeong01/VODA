package com.ssafy.be.global.s3.controller;

import com.ssafy.be.global.common.enums.S3Purpose;
import com.ssafy.be.global.s3.dto.PresignedUrlResponse;
import com.ssafy.be.global.s3.service.S3Service;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/s3")
@RequiredArgsConstructor
public class S3Controller {

  private final S3Service s3Service;

  @GetMapping("/presigned-url")
  public ResponseEntity<PresignedUrlResponse> getPresignedUrl(
      @RequestParam S3Purpose purpose,
      @RequestParam String fileName,
      @RequestParam String contentType) {

    return ResponseEntity.ok(s3Service.getPresignedUrl(purpose, fileName, contentType));
  }
}
