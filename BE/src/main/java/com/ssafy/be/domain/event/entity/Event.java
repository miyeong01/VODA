package com.ssafy.be.domain.event.entity;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.global.common.entity.BaseEntity;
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

@Builder
@Entity
@Table(name = "events")
@Getter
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
  private EventCategory category;

  @Column(nullable = false, length = 500)
  private String aiMessage;

  @Column(nullable = false)
  private int aiScore;

  @Column(nullable = false)
  private LocalDateTime startDateTime;

  @Column(nullable = false)
  private LocalDateTime endDateTime;

  @Column(length = 1023)
  private String clipUrl;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "store_id", nullable = false)
  private Store store;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "video_id")
  private Video video;

  @Builder.Default
  @OneToMany(mappedBy = "event", cascade = CascadeType.ALL, orphanRemoval = true)
  private List<AiDetectionItem> aiDetectionItems = new ArrayList<>();

  public static Event create(Store store, Video video, EventCategory category,
      String aiMessage, int aiScore,
      LocalDateTime startDateTime, LocalDateTime endDateTime) {
    return Event.builder()
        .store(store)
        .video(video)
        .category(category)
        .aiMessage(aiMessage)
        .aiScore(aiScore)
        .startDateTime(startDateTime)
        .endDateTime(endDateTime)
        .clipUrl(null)
        .build();
  }

  public void addAiDetectionItem(AiDetectionItem item) {
    this.aiDetectionItems.add(item); // 1. 내 리스트에 추가
    item.assignEvent(this);          // 2. 아이템에게 "너 주인은 나야"라고 알려줌
  }

  // TODO: 나중에 AI가 URL 주면 업데이트하는 메서드
  public void updateClipUrl(String clipUrl) {
    this.clipUrl = clipUrl;
  }
}
