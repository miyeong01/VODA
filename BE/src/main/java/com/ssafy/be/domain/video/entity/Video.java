package com.ssafy.be.domain.video.entity;

import com.ssafy.be.domain.camera.entity.Camera;
import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.global.common.entity.BaseEntity;
import com.ssafy.be.global.common.enums.CameraRole;
import jakarta.persistence.*;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import lombok.AccessLevel;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Table(name = "videos")
@Getter
@Builder
@AllArgsConstructor
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE videos SET is_deleted = true WHERE video_id = ?")
@SQLRestriction("is_deleted = false")
public class Video extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long videoId;

  @Column(length = 1023)
  private String videoUrl;

  @Column(length = 1023)
  private String thumbnailUrl;

  private Integer duration;

  private LocalDateTime startDateTime;

  @Enumerated(EnumType.STRING)
  @Column(length = 20)
  private CameraRole cameraRole;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "camera_id")
  private Camera camera;

  @Builder.Default
  @OneToMany(mappedBy = "video", cascade = CascadeType.ALL)
  private List<Event> events = new ArrayList<>();

  public void updateVideoInfo(String videoUrl, Integer duration) {
    this.videoUrl = videoUrl;
    this.duration = duration;
  }
}
