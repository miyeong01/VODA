package com.ssafy.be.domain.store.service;

import com.ssafy.be.domain.auth.exception.UserNotFoundException;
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
import java.util.List;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class StoreService {

  private final StoreRepository storeRepository;
  private final CameraRepository cameraRepository;
  private final UserRepository userRepository;

  /**
   * 점주 소유 점포 목록 조회
   */
  public List<StoreSummaryResponse> getMyStores(Long userId) {
    // 1. 처리: 점주가 소유한 점포 리스트 조회
    List<Store> stores = storeRepository.findAllByUser_UserId(userId);

    // 2. 반환: DTO 변환 (각 점포별 카메라 개수 조회 포함)
    return stores.stream()
        .map(store -> {
          Integer cameraCount = cameraRepository.countByStore_StoreId(store.getStoreId());
          return StoreSummaryResponse.of(store, cameraCount);
        })
        .collect(Collectors.toList());
  }

  /**
   * 점포 설정 상세 조회
   */
  public StoreSettingDetailResponse getStoreSettingDetail(Long userId, Long storeId) {
    // 1. 검증: 점포 존재 여부 및 소유권 확인
    Store store = validateStore(userId, storeId);

    // 2. 처리: 점주 소유 전체 점포 목록 및 현재 점포 상세 가공
    List<StoreSummaryResponse> myStores = getMyStores(userId);

    StoreSettingDetailResponse.CurrentStoreDetail currentDetail = StoreSettingDetailResponse.CurrentStoreDetail.builder()
        .name(store.getName())
        .location(store.getLocation())
        .greetingMsg(store.getGreetingMsg())
        .greetingVoiceUrl(store.getGreetingVoiceUrl())
        .suspiciousMsg(store.getSuspiciousMsg())
        .suspiciousVoiceUrl(store.getSuspiciousVoiceUrl())
        .longTermStayMsg(store.getLongTermStayMsg())
        .longTermStayVoiceUrl(store.getLongTermStayVoiceUrl())
        .enableRealtimeAlarm(store.isEnableRealtimeAlarm())
        .enableCustomerCall(store.isEnableCustomerCall())
        .callStartTime(store.getCallStartTime())
        .callEndTime(store.getCallEndTime())
        .build();

    // 3. 반환
    return StoreSettingDetailResponse.builder()
        .currentStore(currentDetail)
        .myStores(myStores)
        .build();
  }

  /**
   * 점포 설정 업데이트
   */
  @Transactional
  public StoreSettingDetailResponse updateStoreSetting(Long userId, Long storeId, StoreSettingUpdateRequest request) {
    // 1. 검증: 점포 소유권 확인
    Store store = validateStore(userId, storeId);

    // 2. 처리: 필드 업데이트 (Null 체크 포함)
    updateStoreFields(store, request);

    // 3. 반환: 수정 후 상세 정보 재조회 및 반환
    return getStoreSettingDetail(userId, storeId);
  }

  /**
   * 신규 점포 생성
   */
  @Transactional
  public StoreCreateResponse createStore(Long userId, StoreCreateRequest request) {
    // 1. 검증: 요청한 사용자가 존재하는지 확인
    User user = userRepository.findById(userId)
        .orElseThrow(UserNotFoundException::new);

    // 2. 처리: 엔티티 생성 및 데이터 매핑
    Store store = Store.builder()
        .user(user)
        .name(request.getName())
        .location(request.getLocation())
        .build();

    // 3. 저장 및 반환
    Store savedStore = storeRepository.save(store);

    return StoreCreateResponse.builder()
        .storeId(savedStore.getStoreId())
        .name(savedStore.getName())
        .build();
  }

  /**
   * 점포 삭제 (Soft Delete)
   */
  @Transactional
  public StoreDeleteResponse deleteStore(Long userId, Long storeId) {
    // 1. 검증: 소유권 확인
    Store store = validateStore(userId, storeId);

    // 2. 처리: 삭제 상태 업데이트
    store.delete();

    // 3. 반환
    return new StoreDeleteResponse(storeId);
  }

  /**
   * 음성 생성 상태 조회
   */
  public StoreVoiceStatusResponse getVoiceStatus(Long storeId) {
    // 1. 검증: 점포 존재 확인 (소유권은 API 설계에 따라 생략 가능하지만, 존재 확인은 필수)
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    // 2. 처리: 모든 URL 생성 완료 여부 확인
    if (store.getGreetingVoiceUrl() == null ||
        store.getSuspiciousVoiceUrl() == null ||
        store.getLongTermStayVoiceUrl() == null) {
      return null;
    }

    // 3. 반환
    return StoreVoiceStatusResponse.builder()
        .greetingVoiceUrl(store.getGreetingVoiceUrl())
        .suspiciousVoiceUrl(store.getSuspiciousVoiceUrl())
        .longTermStayVoiceUrl(store.getLongTermStayVoiceUrl())
        .build();
  }

  // ================== 공통 검증 및 유틸리티 로직 ==================

  private Store validateStore(Long userId, Long storeId) {
    Store store = storeRepository.findById(storeId)
        .orElseThrow(StoreNotFoundException::new);

    if (!store.getUser().getUserId().equals(userId)) {
      throw new StoreAccessDeniedException();
    }
    return store;
  }

  private void updateStoreFields(Store store, StoreSettingUpdateRequest request) {
    if (request.getName() != null) store.updateName(request.getName());
    if (request.getLocation() != null) store.updateLocation(request.getLocation());

    if (request.getGreetingMsg() != null) store.updateGreetingVoice(request.getGreetingMsg(), null);
    if (request.getSuspiciousMsg() != null) store.updateSuspiciousVoice(request.getSuspiciousMsg(), null);
    if (request.getLongTermStayMsg() != null) store.updateLongTermStayVoice(request.getLongTermStayMsg(), null);

    if (request.getEnableRealtimeAlarm() != null) store.updateRealtimeAlarm(request.getEnableRealtimeAlarm());
    if (request.getEnableCustomerCall() != null) store.updateCustomerCall(request.getEnableCustomerCall());
    if (request.getCallStartTime() != null) store.updateCallStartTime(request.getCallStartTime());
    if (request.getCallEndTime() != null) store.updateCallEndTime(request.getCallEndTime());
  }
}