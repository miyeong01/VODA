package com.ssafy.be.global.common.util;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * S3 키를 CloudFront URL로 변환하는 유틸리티
 */
@Component
public class S3UrlUtil {

  @Value("${storage.cloudfront-url}")
  private String cloudfrontUrl;

  /**
   * S3 키를 CloudFront URL로 변환
   * 
   * @param s3Key S3 객체 키 (예: "clip/uuid_filename.mp4")
   * @return CloudFront URL (예: "https://d1xbozanlc1pwu.cloudfront.net/clip/uuid_filename.mp4")
   *         또는 null (s3Key가 null이거나 비어있는 경우)
   */
  public String toUrl(String s3Key) {
    if (s3Key == null || s3Key.isEmpty()) {
      return null;
    }
    return cloudfrontUrl + "/" + s3Key;
  }
}
