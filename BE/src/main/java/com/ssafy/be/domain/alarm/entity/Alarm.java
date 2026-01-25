package com.ssafy.be.domain.alarm.entity;

import com.ssafy.be.domain.event.entity.Event;
import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import java.time.LocalDateTime;
import lombok.AccessLevel;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Table(name = "alarms")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE alarms SET is_deleted = true WHERE alarm_id = ?")
@SQLRestriction("is_deleted = false")
public class Alarm extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long alarmId;

  @Column(nullable = false)
  private LocalDateTime time;

  @Column(nullable = false)
  private String message;

  @Column(nullable = false)
  private boolean isRead = false;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "store_id", nullable = false)
  private Store store;

  @OneToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "event_id", nullable = false, unique = true)
  private Event event;

  @Builder(access = AccessLevel.PRIVATE)
  private Alarm(String message, Store store, Event event, LocalDateTime time) {
    this.message = message;
    this.store = store;
    this.event = event;
    this.time = time;
    this.isRead = false;
  }

  public static Alarm of(String message, Store store, Event event, LocalDateTime time) {
    return Alarm.builder()
        .message(message)
        .store(store)
        .event(event)
        .time(time)
        .build();
  }

  public void markAsRead() {
    this.isRead = true;
  }
}
