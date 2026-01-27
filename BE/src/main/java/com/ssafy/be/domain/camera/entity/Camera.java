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
  private CameraRole role;

  @Column(nullable = false, length = 50)
  private String customName;

  @Column(length = 255)
  private String url;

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

  public static Camera create(Store store, CameraRole role, String customName) {
    return Camera.builder()
        .store(store)
        .role(role)
        .customName(customName)
        .url(null)
        .build();
  }

  public void updateCustomName(String customName) {
    this.customName = customName;
  }
}
