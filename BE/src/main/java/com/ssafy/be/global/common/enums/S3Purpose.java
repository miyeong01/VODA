package com.ssafy.be.global.common.enums;

import java.util.List;
import lombok.Getter;
import lombok.RequiredArgsConstructor;

@Getter
@RequiredArgsConstructor
public enum S3Purpose {

  // 1. CCTV 클립
  CLIP("clip", List.of("video/mp4", "video/webm")),

  // 2. CCTV 풀 영상
  FULL("full", List.of("video/mp4", "video/webm")),

  // 3. TTS
  VOICE("voice", List.of("audio/mpeg")),

  // 4. 프로필 이미지
  PROFILE("profile", List.of("image/jpeg", "image/png", "image/jpg", "image/webp")),

  // 5. 썸네일 이미지
  THUMBNAIL("thumbnail", List.of("image/jpeg", "image/png", "image/jpg", "image/webp"));

  private final String subPath;        // S3 폴더 이름
  private final List<String> allowedMimeTypes; // 허용된 파일 타입 리스트
}