package com.ssafy.be.domain.aianalysis.dto.response;

import lombok.AllArgsConstructor;
import lombok.Getter;

@Getter
@AllArgsConstructor
public class AiVideoStartResponse {

  private Long videoId;
  private String greetingVoiceUrl;  // 인사 TTS 음성 URL
}
