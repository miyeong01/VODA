package com.ssafy.be.global.external.gms;

import com.ssafy.be.global.external.gms.dto.TtsRequest;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;

@FeignClient(name = "gmsTtsClient", url = "https://gms.ssafy.io/gmsapi/api.openai.com/v1/audio/speech")
public interface GmsTtsClient {

  @PostMapping(consumes = "application/json")
  byte[] generateSpeech(
      @RequestHeader("Authorization") String bearerToken,
      @RequestBody TtsRequest request
  );
}
