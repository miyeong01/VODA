package com.ssafy.be.domain.kiosk.entity;

import com.ssafy.be.domain.store.entity.Store;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Entity
@Table(name = "analysis_sessions")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class AnalysisSession {

  @Id
  @Column(length = 36)
  private String sessionId;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "store_id", nullable = false)
  private Store store;

  private Long videoId;

  @Column(columnDefinition = "TEXT")
  private String aiDetectedItems;

  @Column(columnDefinition = "TEXT")
  private String customerItems;

  @Column(columnDefinition = "TEXT")
  private String mismatchResult;

  @Column(length = 1023)
  private String thumbnailUrl;

  @Column(length = 1023)
  private String hallClipUrl;

  @Column(length = 1023)
  private String kioskClipUrl;

  @Enumerated(EnumType.STRING)
  @Column(nullable = false, length = 20)
  private AnalysisStatus status;

  private LocalDateTime startDateTime;

  private LocalDateTime endDateTime;

  @Column(nullable = false)
  private LocalDateTime createdAt;

  @Column(nullable = false)
  private LocalDateTime expiresAt;

  @Builder
  private AnalysisSession(String sessionId, Store store, Long videoId, String aiDetectedItems,
      AnalysisStatus status, LocalDateTime startDateTime, LocalDateTime createdAt, LocalDateTime expiresAt) {
    this.sessionId = sessionId;
    this.store = store;
    this.videoId = videoId;
    this.aiDetectedItems = aiDetectedItems;
    this.status = status;
    this.startDateTime = startDateTime;
    this.createdAt = createdAt;
    this.expiresAt = expiresAt;
  }

  public static AnalysisSession create(String sessionId, Store store) {
    return AnalysisSession.builder()
        .sessionId(sessionId)
        .store(store)
        .status(AnalysisStatus.PENDING)
        .createdAt(LocalDateTime.now())
        .expiresAt(LocalDateTime.now().plusMinutes(10))
        .build();
  }

  public void complete() {
    this.status = AnalysisStatus.COMPLETED;
  }

  public void expire() {
    this.status = AnalysisStatus.EXPIRED;
  }

  public boolean isExpired() {
    return LocalDateTime.now().isAfter(this.expiresAt) || this.status == AnalysisStatus.EXPIRED;
  }

  public void savePaymentInfo(String customerItems, String mismatchResult) {
    this.customerItems = customerItems;
    this.mismatchResult = mismatchResult;
    this.status = AnalysisStatus.PAYMENT_CHECKED;
  }

  public void updateAiDetection(Long videoId, String aiDetectedItems, LocalDateTime startDateTime) {
    this.videoId = videoId;
    this.aiDetectedItems = aiDetectedItems;
    this.startDateTime = startDateTime;
  }

  public void updateCustomerItems(String customerItems) {
    this.customerItems = customerItems;
  }

  public void saveMismatchResult(String mismatchResult) {
    this.mismatchResult = mismatchResult;
  }

  public void updateClipUrls(String hallClipUrl, String kioskClipUrl, LocalDateTime endDateTime, String thumbnailUrl) {
    this.hallClipUrl = hallClipUrl;
    this.kioskClipUrl = kioskClipUrl;
    this.endDateTime = endDateTime;
    this.thumbnailUrl = thumbnailUrl;
  }
}
