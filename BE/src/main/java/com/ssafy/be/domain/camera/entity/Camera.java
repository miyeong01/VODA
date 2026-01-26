package com.ssafy.be.domain.camera.entity;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Getter
@Table(name = "cameras")
@Builder
@AllArgsConstructor
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE cameras SET is_deleted = true WHERE camera_id = ?")
@SQLRestriction("is_deleted = false")
public class Camera extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long cameraId;

  @Column(nullable = false, length = 50)
  private String cameraName;

  @Enumerated(EnumType.STRING)
  @Column(nullable = false)
  private CameraRole role;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "store_id", nullable = false)
  private Store store;

  public static Camera create(Store store, String cameraName, CameraRole role) {
    return Camera.builder()
        .store(store)
        .cameraName(cameraName)
        .role(role)
        .build();
  }

  public void updateCameraName(String cameraName) {
    this.cameraName = cameraName;
  }
}