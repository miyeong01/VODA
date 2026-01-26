package com.ssafy.be.domain.camera.entity;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.global.common.entity.BaseEntity;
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
// soft delete (실제로 지우지 않고 update 쿼리 날림)
@SQLDelete(sql = "UPDATE cameras SET is_deleted = true WHERE camera_id = ?")
// 조회 시 자동으로 'is_deleted = false' 조건 추가
@SQLRestriction("is_deleted = false")
public class Camera extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long cameraId;

  @Column(nullable = false, length = 50)
  private String cameraName;

  @Column(length = 255)
  private String url;

  @Enumerated(EnumType.STRING)
  @Column(nullable = false)
  private CameraRole role;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "store_id", nullable = false)
  private Store store;

  @Builder
  private Camera(String cameraName, String url, CameraRole role, Store store) {
    this.cameraName = cameraName;
    this.url = url;
    this.role = role;
    this.store = store;
  }

  public static Camera of(Store store, String cameraName, String url, CameraRole role) {
    return Camera.builder()
        .store(store)
        .cameraName(cameraName)
        .url(url)
        .role(role)
        .build();
  }

  public void updateCameraName(String cameraName) {
    this.cameraName = cameraName;
  }
}