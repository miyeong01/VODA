package com.ssafy.be.domain.call.repository;

import com.ssafy.be.domain.call.entity.Call;
import com.ssafy.be.global.common.enums.CallStatus;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface CallRepository extends JpaRepository<Call, Long> {

  // 특정 점포의 특정 상태들(WAITING, ACTIVE) 중 가장 최신 것 조회
  // 용도: "지금 통화 중인가요?" 체크 (중복 요청 방지, 새로고침 대응)
  Optional<Call> findFirstByStore_StoreIdAndStatusInOrderByCreatedAtDesc(
      Long storeId,
      List<CallStatus> statuses
  );

  // 60초 지난 WAITING 상태 있는지 조회
  List<Call> findAllByStatusAndCreatedAtBefore(CallStatus status, LocalDateTime createdAt);
}
