package com.ssafy.be.global.s3.service;

import com.ssafy.be.global.common.enums.S3Purpose;
import com.ssafy.be.global.s3.dto.PresignedUrlResponse;
import java.time.Duration;
import java.time.LocalDateTime;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;
import software.amazon.awssdk.services.s3.presigner.model.PutObjectPresignRequest;

@Service
@RequiredArgsConstructor
public class S3Service {

  private final S3Presigner s3Presigner;

  @Value("${spring.cloud.aws.s3.bucket}")
  private String bucket;

  @Value("${storage.cloudfront-url}")
  private String cloudfrontUrl;

  public PresignedUrlResponse getPresignedUrl(S3Purpose purpose, String fileName, String contentType) {
    // 1. 저장 경로 및 파일명 생성
    String objectKey = String.format("%s/%s_%s", purpose, UUID.randomUUID(), fileName);

    // 2. S3 업로드 요청 정보 설정
    PutObjectRequest putObjectRequest = PutObjectRequest.builder()
        .bucket(bucket)
        .key(objectKey)
        .contentType(contentType)
        .build();

    // 3. Presigned URL 생성 (10분)
    PutObjectPresignRequest presignRequest = PutObjectPresignRequest.builder()
        .signatureDuration(Duration.ofMinutes(10))
        .putObjectRequest(putObjectRequest)
        .build();

    String presignedUrl = s3Presigner.presignPutObject(presignRequest).url().toString();

    return new PresignedUrlResponse(presignedUrl, objectKey, LocalDateTime.now().plusMinutes(10));
  }

  /**
   * DB에 저장된 objectKey를 CloudFront URL로 변환
   */
  public String getFullUrl(String objectKey) {
    if (objectKey == null || objectKey.isBlank()) return null;
    return String.format("%s/%s", cloudfrontUrl, objectKey);
  }
}
