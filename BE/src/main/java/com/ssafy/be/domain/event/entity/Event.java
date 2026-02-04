package com.ssafy.be.domain.event.entity;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.global.common.entity.BaseEntity;
import com.ssafy.be.global.common.enums.EventType;
import jakarta.persistence.*;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import lombok.AccessLevel;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Table(name = "events")
@Getter
@Builder
@AllArgsConstructor
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE events SET is_deleted = true WHERE event_id = ?")
@SQLRestriction("is_deleted = false")
public class Event extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long eventId;

  @Enumerated(EnumType.STRING)
  @Column(nullable = false)
  private EventType category;

  @Column(length = 500)
  private String aiMessage;

  @Column
  private Integer aiScore;

  private LocalDateTime startDateTime;

  @Column
  private LocalDateTime endDateTime;

  @Column(length = 1023)
  private String clipUrl;

  @Column(length = 1023)
  private String kioskClipUrl;

  @Column(length = 1023)
  private String thumbnailUrl;

  // 오류신고 관련 필드
  @Column
  private Boolean errorCheck;

  @Column(length = 500)
  private String errorComment;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "store_id", nullable = false)
  private Store store;

  @Setter
  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "video_id")
  private Video video;

  @Builder.Default
  @OneToMany(mappedBy = "event", cascade = CascadeType.ALL)
  private List<AiDetectionItem> aiDetectionItems = new ArrayList<>();

  public void updateClipUrl(String clipUrl) {
    this.clipUrl = clipUrl;
  }

  public void updateEndInfo(String clipUrl, LocalDateTime endDateTime) {
    this.clipUrl = clipUrl;
    this.endDateTime = endDateTime;
  }

  public void updateMismatchEndInfo(String hallClipUrl, String kioskClipUrl, LocalDateTime endDateTime) {
    this.clipUrl = hallClipUrl;
    this.kioskClipUrl = kioskClipUrl;
    this.endDateTime = endDateTime;
  }

  public void addAiDetectionItem(AiDetectionItem item) {
    this.aiDetectionItems.add(item);
  }

  public void updateThumbnail(String thumbnailUrl) {
    this.thumbnailUrl = thumbnailUrl;
  }

  public void updateAiMessage(String aiMessage) {
    this.aiMessage = aiMessage;
  }

  public void updateErrorReport(Boolean errorCheck, String errorComment) {
    this.errorCheck = errorCheck;
    this.errorComment = errorComment;
  }
}
