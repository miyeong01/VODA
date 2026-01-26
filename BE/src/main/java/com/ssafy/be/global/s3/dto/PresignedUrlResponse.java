package com.ssafy.be.global.s3.dto;

import java.time.LocalDateTime;
import lombok.Builder;

@Builder
public record PresignedUrlResponse(
  String presignedUrl,
  String objectKey,
  LocalDateTime expiresAt
) {}
