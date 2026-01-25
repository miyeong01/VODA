package com.ssafy.be.domain.event.entity;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import lombok.AccessLevel;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Table(name = "events")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE events SET is_deleted = true WHERE event_id = ?")
@SQLRestriction("is_deleted = false")
public class Event extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long eventId;

  @Enumerated(EnumType.STRING)
  @Column(nullable = false)
  private EventCategory category; // THEFT, MISMATCH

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

  @OneToMany(mappedBy = "event", cascade = CascadeType.ALL)
  private List<AiDetectionItem> aiDetectionItems = new ArrayList<>();

  @Builder
  private Event(EventCategory category, String aiMessage, int aiScore,
      LocalDateTime startDateTime, LocalDateTime endDateTime,
      String clipUrl, Store store, Video video) {
    this.category = category;
    this.aiMessage = aiMessage;
    this.aiScore = aiScore;
    this.startDateTime = startDateTime;
    this.endDateTime = endDateTime;
    this.clipUrl = clipUrl;
    this.store = store;
    this.video = video;
  }

  // 🌟 나중에 AI가 URL 주면 업데이트하는 메서드
  public void updateClipUrl(String clipUrl) {
    this.clipUrl = clipUrl;
  }
}
