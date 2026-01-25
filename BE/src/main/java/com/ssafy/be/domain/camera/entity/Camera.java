package com.ssafy.be.domain.camera.entity;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.global.common.entity.BaseEntity;
import com.ssafy.be.global.common.enums.CameraRole;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Getter
@Table(name = "cameras")
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE cameras SET is_deleted = true WHERE camera_id = ?")
@SQLRestriction("is_deleted = false")
public class Camera extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long cameraId;

  @Enumerated(EnumType.STRING)
  @Column(nullable = false, length = 20)
  private CameraRole role; // 시스템 식별용 (KIOSK, MAIN_HALL)

  @Column(nullable = false, length = 50)
  private String customName; // 사용자 표시용 이름 (예: "1층 키오스크")

  @Column(length = 255)
  private String url;

  @Column(nullable = false)
  private boolean isDeleted = false;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "store_id", nullable = false)
  private Store store;

  @Builder
  private Camera(Store store, CameraRole role, String customName, String url) {
    this.store = store;
    this.role = role;
    this.customName = customName;
    this.url = url;
  }

  // StoreService에서 사용할 생성 메서드
  public static Camera create(Store store, CameraRole role, String customName) {
    return Camera.builder()
        .store(store)
        .role(role)
        .customName(customName)
        .url(null) // 초기에는 URL 없음 (WebRTC 연결 시 결정됨)
        .build();
  }

  // 이름 수정 비즈니스 로직
  public void updateCustomName(String customName) {
    this.customName = customName;
  }
}