package com.ssafy.be.global.s3.service;

import com.ssafy.be.global.common.enums.S3Purpose;
import com.ssafy.be.global.s3.dto.PresignedUrlResponse;
import com.ssafy.be.global.s3.exception.S3InvalidFileTypeException;
import com.ssafy.be.global.s3.exception.S3ServiceException;
import java.time.Duration;
import java.time.LocalDateTime;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import software.amazon.awssdk.core.exception.SdkException;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.DeleteObjectRequest;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;
import software.amazon.awssdk.services.s3.presigner.model.PutObjectPresignRequest;

@Slf4j
@Service
@RequiredArgsConstructor
public class S3Service {

  private final S3Presigner s3Presigner;
  private final S3Client s3Client;

  @Value("${spring.cloud.aws.s3.bucket}")
  private String bucket;

  @Value("${storage.cloudfront-url}")
  private String cloudfrontUrl;

  /**
   * 프론트엔드 직접 업로드를 위한 Presigned URL 발급
   */
  public PresignedUrlResponse getPresignedUrl(S3Purpose purpose, String fileName, String contentType) {
    // 0. 파일 타입 검증
    validateContentType(purpose, contentType);

    try {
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
    } catch (SdkException e) {
      throw new S3ServiceException("S3 URL 발급 중 서버 오류가 발생했습니다.", e);
    }
  }

  /**
   * 서버에서 생성된 데이터(TTS, AI 영상 등)를 S3에 직접 업로드
   * @param contentType 파일 타입 (예: "audio/mpeg", "video/mp4")
   */
  public String uploadDirect(byte[] data, String fileName, S3Purpose purpose, String contentType) {
    validateContentType(purpose, contentType);

    try {
      String objectKey = String.format("%s/%s_%s", purpose.getSubPath(), UUID.randomUUID(), fileName);

      PutObjectRequest putObjectRequest = PutObjectRequest.builder()
          .bucket(bucket)
          .key(objectKey)
          .contentType(contentType)
          .build();

      s3Client.putObject(putObjectRequest, RequestBody.fromBytes(data));

      return objectKey;
    } catch (SdkException e) {
      throw new S3ServiceException("S3 직접 업로드 중 오류가 발생했습니다.", e);
    }
  }

  /**
   * 기존에 생성된 음성 삭제하는 용도로 사용
   */
  public void deleteFile(String objectKey) {
    try {
      DeleteObjectRequest deleteObjectRequest = DeleteObjectRequest.builder()
          .bucket(bucket)
          .key(objectKey)
          .build();
      s3Client.deleteObject(deleteObjectRequest);
    } catch (SdkException e) {
      throw new S3ServiceException("S3 파일 삭제 중 오류 발생", e);
    }
  }

  /**
   * DB에 저장된 objectKey를 CloudFront URL로 변환
   */
  public String getFullUrl(String objectKey) {
    if (objectKey == null || objectKey.isBlank()) return null;
    return String.format("%s/%s", cloudfrontUrl, objectKey);
  }

  /**
   * 허용된 파일 형식인지 검증
   * S3Purpose Enum에 정의된 리스트에 없으면 예외 발생
   */
  private void validateContentType(S3Purpose purpose, String contentType) {
    if (contentType == null) {
      throw new S3InvalidFileTypeException("파일 형식을 알 수 없습니다.");
    }

    // 대소문자 무시하고 리스트 포함 여부 확인
    boolean isAllowed = purpose.getAllowedMimeTypes().stream()
        .anyMatch(allowed -> allowed.equalsIgnoreCase(contentType));

    if (!isAllowed) {
      log.warn("파일 형식 차단됨... Purpose: {}, RequestType: {}", purpose, contentType);
      throw new S3InvalidFileTypeException(
          String.format("[%s] 용도에는 [%s] 형식을 업로드할 수 없습니다. 허용 목록: %s",
              purpose.getSubPath(), contentType, purpose.getAllowedMimeTypes())
      );
    }
  }
}
