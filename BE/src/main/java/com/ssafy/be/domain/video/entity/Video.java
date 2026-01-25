package com.ssafy.be.domain.video.entity;

import com.ssafy.be.domain.camera.entity.Camera;
import com.ssafy.be.global.common.entity.BaseEntity;
import com.ssafy.be.domain.camera.entity.Camera;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;
import java.time.LocalDateTime;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Table(name = "videos")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE videos SET is_deleted = true WHERE video_id = ?")
@SQLRestriction("is_deleted = false")
public class Video extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long videoId;

  @Column(nullable = false)
  private String videoUrl;

  @Column(length = 1023)
  private String thumbnailUrl;

  @Column(nullable = false)
  private int duration;

  @Column(nullable = false)
  private LocalDateTime startDateTime;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "camera_id", nullable = false)
  private Camera camera;
}
