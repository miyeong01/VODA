package com.ssafy.be.domain.event.entity;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import java.util.ArrayList;
import java.util.List;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "events")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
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
  private int startOffset;

  @Column(nullable = false)
  private int endOffset;

  private String clipUrl;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "store_id", nullable = false)
  private Store store;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "video_id", nullable = false)
  private Video video;

  @OneToMany(mappedBy = "event", cascade = CascadeType.ALL)
  private List<AiDetectionItem> aiDetectionItems = new ArrayList<>();
}
