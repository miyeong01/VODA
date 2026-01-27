package com.ssafy.be.global.external.gms.dto;

import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class TtsRequest {
  private String model; // "gpt-4o-mini-tts"
  private String input;
  private String voice; // "nova" 등
  private String response_format; // "mp3"
}