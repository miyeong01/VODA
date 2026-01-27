package com.ssafy.be.domain.store.controller;

import com.ssafy.be.domain.store.dto.request.StoreCreateRequest;
import com.ssafy.be.domain.store.dto.request.StoreSettingUpdateRequest;
import com.ssafy.be.domain.store.dto.response.StoreCreateResponse;
import com.ssafy.be.domain.store.dto.response.StoreDeleteResponse;
import com.ssafy.be.domain.store.dto.response.StoreSettingDetailResponse;
import com.ssafy.be.domain.store.dto.response.StoreSummaryResponse;
import com.ssafy.be.domain.store.dto.response.StoreVoiceStatusResponse;
import com.ssafy.be.domain.store.exception.TTSGenerationException;
import com.ssafy.be.domain.store.exception.TTSTimeoutException;
import com.ssafy.be.domain.store.service.StoreService;
import com.ssafy.be.global.common.template.ResTemplate;
import jakarta.validation.Valid;
import java.security.Principal;
import java.util.List;
import java.util.concurrent.ForkJoinPool;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.concurrent.DelegatingSecurityContextRunnable;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.context.SecurityContext;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.context.request.async.DeferredResult;

@RestController
@RequestMapping("/stores")
@RequiredArgsConstructor
public class StoreController {

  private final StoreService storeService;

  @GetMapping
  public ResTemplate<List<StoreSummaryResponse>> getMyStores(Principal principal) {
    // Principal에서 저장된 UserId(String)를 꺼내 Long으로 변환
    Long userId = Long.parseLong(principal.getName());
    List<StoreSummaryResponse> response = storeService.getMyStores(userId);
    return ResTemplate.success(HttpStatus.OK, "점포 목록 조회가 완료되었습니다.", response);
  }

  @GetMapping("/{storeId}/settings")
  public ResTemplate<StoreSettingDetailResponse> getStoreSettingDetail(
      @PathVariable Long storeId,
      Principal principal
  ) {
    Long userId = Long.parseLong(principal.getName());
    StoreSettingDetailResponse response = storeService.getStoreSettingDetail(userId, storeId);
    return ResTemplate.success(
        HttpStatus.OK,
        "점포 설정 및 목록 조회가 완료되었습니다.",
        response
    );
  }

  @PatchMapping("/{storeId}/settings")
  public ResTemplate<StoreSettingDetailResponse> updateStoreSetting(
      @PathVariable Long storeId,
      @Valid @RequestBody StoreSettingUpdateRequest request,
      Principal principal
  ) {
    Long userId = Long.parseLong(principal.getName());
    StoreSettingDetailResponse response = storeService.updateStoreSetting(userId, storeId, request);
    return ResTemplate.success(
        HttpStatus.OK,
        "점포 설정이 업데이트되었습니다.",
        response
    );
  }

  @PostMapping
  public ResTemplate<StoreCreateResponse> createStore(
      @Valid @RequestBody StoreCreateRequest request,
      Principal principal
  ) {
    Long userId = Long.parseLong(principal.getName());
    StoreCreateResponse response = storeService.createStore(userId, request);
    return ResTemplate.success(
        HttpStatus.CREATED,
        "점포가 성공적으로 등록되었습니다.",
        response
    );
  }

  @DeleteMapping("/{storeId}")
  public ResTemplate<StoreDeleteResponse> deleteStore(
      @PathVariable Long storeId,
      Principal principal
  ) {
    Long userId = Long.parseLong(principal.getName());
    StoreDeleteResponse response = storeService.deleteStore(userId, storeId);
    return ResTemplate.success(
        HttpStatus.OK,
        "점포 삭제가 완료되었습니다.",
        response
    );
  }

  // 서버 부하 때문에 Long Polling 대신 일반 Polling 방식으로 변경
  @GetMapping("/{storeId}/voice-status")
  public ResTemplate<StoreVoiceStatusResponse> getVoiceStatus(
      @PathVariable Long storeId,
      Principal principal
  ) {
//    // 30초(30,000ms) 타임아웃 설정
//    DeferredResult<ResTemplate<StoreVoiceStatusResponse>> deferredResult = new DeferredResult<>(30000L);
//
//    // 1. 현재 스레드의 SecurityContext 캡처 (메인 스레드의 로그인 정보)
//    SecurityContext context = SecurityContextHolder.getContext();
//
//    deferredResult.onTimeout(() ->
//        deferredResult.setErrorResult(new TTSTimeoutException())
//    );
//
//    // 2. 비동기 작업 정의
//    Runnable task = () -> {
//      try {
//
//        boolean isCompleted = false;
//        while (!isCompleted && !deferredResult.isSetOrExpired()) {
//          StoreVoiceStatusResponse response = storeService.getVoiceStatus(storeId);
//
//          if (response != null) {
//            deferredResult.setResult(ResTemplate.success(
//                HttpStatus.OK,
//                "TTS 생성이 완료되었습니다.",
//                response
//            ));
//            isCompleted = true;
//          } else {
//            Thread.sleep(2000); // 2초 폴링
//          }
//        }
//      } catch (InterruptedException e) {
//        // 스레드 인터럽트 발생 시 처리
//        Thread.currentThread().interrupt(); // 인터럽트 상태 복구 권장
//        deferredResult.setErrorResult(new TTSGenerationException());
//      }
//    };
//
//    // 3. DelegatingSecurityContextRunnable로 감싸기
//    DelegatingSecurityContextRunnable wrappedTask = new DelegatingSecurityContextRunnable(task, context);
//
//    // 4. 실행
//    ForkJoinPool.commonPool().submit(wrappedTask);
//
//    return deferredResult;
    Long userId = Long.parseLong(principal.getName());

    // 서비스 호출 (비동기 대기 없이 바로 리턴)
    StoreVoiceStatusResponse response = storeService.getVoiceStatus(userId, storeId);

    return ResTemplate.success(HttpStatus.OK, "TTS 상태 조회 성공", response);
  }
}