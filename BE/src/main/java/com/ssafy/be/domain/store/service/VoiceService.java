package com.ssafy.be.domain.store.service;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.exception.StoreNotFoundException;
import com.ssafy.be.domain.store.repository.StoreRepository;
import com.ssafy.be.global.common.enums.S3Purpose;
import com.ssafy.be.global.external.gms.GmsTtsClient;
import com.ssafy.be.global.external.gms.dto.TtsRequest;
import com.ssafy.be.global.s3.exception.S3ServiceException;
import com.ssafy.be.global.s3.service.S3Service;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Slf4j
@Service
@RequiredArgsConstructor
public class VoiceService {

  private final GmsTtsClient gmsTtsClient;
  private final S3Service s3Service;
  private final StoreRepository storeRepository;

  @Value("${gms.key}") // .env나 yml에 설정한 GMS KEY
  private String gmsKey;

  /**
   * 비동기 TTS 생성 및 업로드
   * @param category : "greeting", "suspicious", "long_term" (프론트에서 오는 문자열)
   */
  @Async
  @Transactional
  public void createAndUploadVoice(Long storeId, String text, String category) {
    if (text == null || text.isBlank()) return;

    try {
      // 1. Store 조회 (기존 파일 확인 및 업데이트용)
      Store store = storeRepository.findById(storeId)
          .orElseThrow(StoreNotFoundException::new);

      // 2. 기존에 S3에 저장된 파일이 있다면 삭제
      deleteOldVoiceFile(store, category);

      // 3. GMS API 호출 (MP3 생성)
      TtsRequest request = TtsRequest.builder()
          .model("gpt-4o-mini-tts")
          .input(text)
          .voice("nova")
          .response_format("mp3")
          .build();

      byte[] audioData = gmsTtsClient.generateSpeech("Bearer " + gmsKey, request);

      // 4. S3 업로드
      String fileName = String.format("voice_%d.mp3", storeId);
      String contentType = "audio/mpeg";

      // 5. S3Service를 통해 바로 업로드
      String objectKey = s3Service.uploadDirect(audioData, fileName, S3Purpose.VOICE, contentType);

      // 6. DB 업데이트
      updateStoreUrl(storeId, category, objectKey);
      log.info("TTS 갱신 완료: StoreId={}, Category={}, Key={}", storeId, category, objectKey);

    } catch (Exception e) {
      log.error("TTS 생성 실패: StoreId={}, Category={}", storeId, category, e);
      throw new S3ServiceException("비동기 TTS 생성 중 오류가 발생했습니다.", e);
    }
  }

  /**
   * 엔티티의 update 메서드를 사용하여 URL 수정
   */
  private void updateStoreUrl(Long storeId, String category, String objectKey) {
    switch (category.toLowerCase()) {
      case "greeting" -> storeRepository.updateGreetingUrl(storeId, objectKey);
      case "suspicious" -> storeRepository.updateSuspiciousUrl(storeId, objectKey);
      case "long_term", "longterm" -> storeRepository.updateLongTermUrl(storeId, objectKey);
    }
  }

  /**
   * 기존 파일 삭제 로직 (가비지 파일 방지)
   */
  private void deleteOldVoiceFile(Store store, String category) {
    String oldKey = null;

    // 엔티티에서 현재 저장된 URL(Key)을 가져옴
    switch (category.toLowerCase()) {
      case "greeting" -> oldKey = store.getGreetingVoiceUrl();
      case "suspicious" -> oldKey = store.getSuspiciousVoiceUrl();
      case "long_term", "longterm" -> oldKey = store.getLongTermStayVoiceUrl();
    }

    // 키가 존재하고, 기본 파일이 아닌 경우에만 S3에서 삭제
    if (oldKey != null && !oldKey.isBlank() && !isDefaultVoiceFile(oldKey)) {
      try {
        s3Service.deleteFile(oldKey);
        log.info("기존 음성 파일 삭제: {}", oldKey);
      } catch (Exception e) {
        log.warn("기존 파일 삭제 실패 (무시하고 진행): {}", oldKey);
      }
    } else if (isDefaultVoiceFile(oldKey)) {
      log.info("기본 음성 파일은 삭제하지 않음: {}", oldKey);
    }
  }

  /**
   * 기본 음성 파일인지 확인 (모든 점포가 공유)
   */
  private boolean isDefaultVoiceFile(String objectKey) {
    if (objectKey == null) return false;
    return objectKey.equals("voice/greeting_voice.mp3")
        || objectKey.equals("voice/suspicious_voice.mp3")
        || objectKey.equals("voice/longterm_voice.mp3");
  }
}