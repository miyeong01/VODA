package com.ssafy.be.domain.store.service;

import com.ssafy.be.domain.aianalysis.service.AiAnalysisService;
import com.ssafy.be.domain.auth.exception.UserNotFoundException;
import com.ssafy.be.domain.camera.entity.Camera;
import com.ssafy.be.domain.camera.repository.CameraRepository;
import com.ssafy.be.domain.store.dto.request.StoreCreateRequest;
import com.ssafy.be.domain.store.dto.request.StoreSettingUpdateRequest;
import com.ssafy.be.domain.store.dto.response.StoreCreateResponse;
import com.ssafy.be.domain.store.dto.response.StoreDeleteResponse;
import com.ssafy.be.domain.store.dto.response.StoreSettingDetailResponse;
import com.ssafy.be.domain.store.dto.response.StoreSummaryResponse;
import com.ssafy.be.domain.store.dto.response.StoreVoiceStatusResponse;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.store.exception.StoreAccessDeniedException;
import com.ssafy.be.domain.store.exception.StoreNotFoundException;
import com.ssafy.be.domain.store.repository.StoreRepository;
import com.ssafy.be.domain.user.entity.User;
import com.ssafy.be.domain.user.repository.UserRepository;
import com.ssafy.be.global.common.enums.CameraRole;

import java.util.List;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class StoreService {

  private final StoreRepository storeRepository;
  private final CameraRepository cameraRepository;
  private final UserRepository userRepository;
  private final AiAnalysisService aiAnalysisService;
  private final VoiceService voiceService;

  @Value("${storage.cloudfront-url}")
  private String cloudFrontUrl;

  public List<StoreSummaryResponse> getMyStores(Long userId) {
    // 1. 점주가 소유한 점포 리스트 조회
    List<Store> stores = storeRepository.findAllByUser_UserId(userId);

    // 2. DTO 변환 (각 점포별 카메라 개수 조회 포함)
    return stores.stream()
        .map(store -> {
          Integer cameraCount = cameraRepository.countByStore_StoreId(store.getStoreId());
          return StoreSummaryResponse.of(store, cameraCount);
        })
        .collect(Collectors.toList());
  }

  @Transactional(readOnly = true)
  public StoreSettingDetailResponse getStoreSettingDetail(Long userId, Long storeId) {
    // 1. 상세 조회를 요청한 점포 정보 가져오기
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    // 2. 권한 확인 (본인의 점포인지 검증)
    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    // 3. 점주 소유 전체 점포 목록 가져오기
    List<StoreSummaryResponse> myStores = getMyStores(userId);

    // 4. DTO
    StoreSettingDetailResponse.CurrentStoreDetail currentDetail = StoreSettingDetailResponse.CurrentStoreDetail.builder()
        .name(store.getName())
        .location(store.getLocation())
        .greetingMsg(store.getGreetingMsg())
        .greetingVoiceUrl(makeFullUrl(store.getGreetingVoiceUrl()))
        .suspiciousMsg(store.getSuspiciousMsg())
        .suspiciousVoiceUrl(makeFullUrl(store.getSuspiciousVoiceUrl()))
        .longTermStayMsg(store.getLongTermStayMsg())
        .longTermStayVoiceUrl(makeFullUrl(store.getLongTermStayVoiceUrl()))
        .enableRealtimeAlarm(store.isEnableRealtimeAlarm())
        .enableCustomerCall(store.isEnableCustomerCall())
        .callStartTime(store.getCallStartTime())
        .callEndTime(store.getCallEndTime())
        .build();

    return StoreSettingDetailResponse.builder()
        .currentStore(currentDetail)
        .myStores(myStores)
        .build();
  }

  @Transactional
  public StoreSettingDetailResponse updateStoreSetting(Long userId, Long storeId, StoreSettingUpdateRequest request) {
    // 1. 점포 조회 및 권한 검증
    Store store = storeRepository.findById(storeId)
        .orElseThrow(() -> new StoreNotFoundException("점포를 찾을 수 없습니다."));

    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException("해당 점포에 대한 수정 권한이 없습니다.");
    }

    // 2. 필드 업데이트 (null이 아닌 값만 업데이트)
    if (request.getName() != null) store.updateName(request.getName());
    if (request.getLocation() != null) store.updateLocation(request.getLocation());

    // 메시지 수정 시 voiceUrl은 null 처리
    if (request.getGreetingMsg() != null) {
      store.updateGreetingVoice(request.getGreetingMsg(), null);
      voiceService.createAndUploadVoice(storeId, request.getGreetingMsg(), "greeting");
    }
    if (request.getSuspiciousMsg() != null) {
      store.updateSuspiciousVoice(request.getSuspiciousMsg(), null);
      voiceService.createAndUploadVoice(storeId, request.getSuspiciousMsg(), "suspicious");
    }
    if (request.getLongTermStayMsg() != null) {
      store.updateLongTermStayVoice(request.getLongTermStayMsg(), null);
      voiceService.createAndUploadVoice(storeId, request.getLongTermStayMsg(), "long_term");
    }

    if (request.getEnableRealtimeAlarm() != null) {
      store.updateRealtimeAlarm(request.getEnableRealtimeAlarm());
    }
    
    // Update call settings together
    if (request.getEnableCustomerCall() != null || 
        request.getCallStartTime() != null || 
        request.getCallEndTime() != null) {
      store.updateCallSettings(
        request.getEnableCustomerCall() != null ? request.getEnableCustomerCall() : store.isEnableCustomerCall(),
        request.getCallStartTime() != null ? request.getCallStartTime() : store.getCallStartTime(),
        request.getCallEndTime() != null ? request.getCallEndTime() : store.getCallEndTime()
      );
    }

    // 3. 수정 후 상세 정보 반환 (기존 상세 조회 DTO 재사용)
    return getStoreSettingDetail(userId, storeId);
  }

  @Transactional
  public StoreCreateResponse createStore(Long userId, StoreCreateRequest request) {
    // 1. 점주(User) 조회
    User user = userRepository.findById(userId)
        .orElseThrow(UserNotFoundException::new);

    // 2. 엔티티 생성 및 데이터 매핑
    Store store = Store.builder()
        .user(user)
        .name(request.getName())
        .location(request.getLocation())
        .build();

    // 3. 저장 및 반환
    Store savedStore = storeRepository.save(store);

      Camera kioskCam = Camera.create(savedStore, CameraRole.KIOSK, "키오스크 카메라");
      Camera mainHallCam = Camera.create(savedStore, CameraRole.MAIN_HALL, "매장 전체 카메라");
    cameraRepository.saveAll(List.of(kioskCam, mainHallCam));

    return StoreCreateResponse.builder()
        .storeId(savedStore.getStoreId())
        .name(savedStore.getName())
        .sessionId(savedStore.getSessionId())
        .build();
  }

  @Transactional
  public StoreDeleteResponse deleteStore(Long userId, Long storeId) {
    // 1. 점포 존재 여부 확인
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    // 2. 권한 검증 (본인의 점포인지 확인)
    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    // 3. Soft Delete (@SQLDelete 어노테이션으로 자동 처리)
    storeRepository.delete(store);

    return new StoreDeleteResponse(storeId);
  }

  @Transactional(readOnly = true)
  public StoreVoiceStatusResponse getVoiceStatus(Long userId, Long storeId) {
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }

    return StoreVoiceStatusResponse.builder()
        .greetingVoiceUrl(makeFullUrl(store.getGreetingVoiceUrl()))
        .suspiciousVoiceUrl(makeFullUrl(store.getSuspiciousVoiceUrl()))
        .longTermStayVoiceUrl(makeFullUrl(store.getLongTermStayVoiceUrl()))
        .build();
  }

  private String makeFullUrl(String objectKey) {
    if (objectKey == null || objectKey.isBlank()) {
      return null;
    }
    // 혹시라도 이미 https로 시작하면 그대로 둠
    if (objectKey.startsWith("https")) {
      return objectKey;
    }
    return cloudFrontUrl + "/" + objectKey;
  }
}
