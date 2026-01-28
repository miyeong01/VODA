package com.ssafy.be.domain.call.entity;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.global.common.entity.BaseEntity;
import com.ssafy.be.global.common.enums.CallStatus;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Index;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.time.LocalDateTime;
import lombok.AccessLevel;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Table(name = "calls", indexes = {
    @Index(name = "idx_call_store_status", columnList = "store_id, status")
})
@Getter
@Builder
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@AllArgsConstructor
@SQLDelete(sql = "UPDATE calls SET is_deleted = true WHERE call_id = ?")
@SQLRestriction("is_deleted = false")
public class Call extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long callId;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "store_id", nullable = false)
  private Store store;

  @Column(nullable = false)
  private String sessionId;

  @Enumerated(EnumType.STRING)
  @Column(nullable = false)
  private CallStatus status;

  private LocalDateTime connectedAt;  // 통화 시작 시간
  private LocalDateTime endedAt;      // 통화 종료/거절 시간

  @Builder
  public Call(Store store, String sessionId) {
    this.store = store;
    this.sessionId = sessionId;
    this.status = CallStatus.WAITING; // 생성 시 무조건 대기 상태
  }

  /**
   * 비즈니스 로직 메서드
   */

  // 1. 통화 수락
  public void accept() {
    this.status = CallStatus.ACTIVE;
    this.connectedAt = LocalDateTime.now();
  }

  // 2. 통화 거절
  public void reject() {
    this.status = CallStatus.REJECTED;
    this.endedAt = LocalDateTime.now();
  }

  // 3. 타임아웃 (스케줄러가 호출)
  public void timeout() {
    this.status = CallStatus.TIMEOUT;
    this.endedAt = LocalDateTime.now();
  }

  // 4. 통화 종료 (정상 통화 후 끊음)
  public void end() {
    this.status = CallStatus.COMPLETED;
    this.endedAt = LocalDateTime.now();
  }
}
