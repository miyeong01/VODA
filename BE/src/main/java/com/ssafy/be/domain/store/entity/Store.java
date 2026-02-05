package com.ssafy.be.domain.store.entity;

import com.ssafy.be.domain.user.entity.User;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import java.time.LocalTime;
import java.util.UUID;
import lombok.AccessLevel;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Builder
@Entity
@Table(name = "stores")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@AllArgsConstructor
@SQLDelete(sql = "UPDATE stores SET is_deleted = true WHERE store_id = ?")
@SQLRestriction("is_deleted = false")
public class Store extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long storeId;

  @Column(nullable = false, unique = true, length = 36)
  private String sessionId;

  @Column(nullable = false, length = 50)
  private String name;

  @Column(nullable = false, length = 100)
  private String location;

  @Builder.Default
  private String greetingMsg = "안녕하세요! 즐거운 쇼핑 되세요.";

  @Builder.Default
  private String suspiciousMsg = "고객님, 상품 확인이 필요합니다.";

  @Builder.Default
  private String longTermStayMsg = "고객님, 장시간 머무르고 계십니다. 도움이 필요하신가요?";

  @Builder.Default
  @Column(length = 500)
  private String greetingVoiceUrl = "voice/greeting_voice.mp3";

  @Builder.Default
  @Column(length = 500)
  private String suspiciousVoiceUrl = "voice/suspicious_voice.mp3";

  @Builder.Default
  @Column(length = 500)
  private String longTermStayVoiceUrl = "voice/longterm_voice.mp3";

  @Builder.Default
  @Column(nullable = false)
  private boolean enableRealtimeAlarm = true;

  @Builder.Default
  @Column(nullable = false)
  private boolean enableCustomerCall = true;

  @Builder.Default
  private LocalTime callStartTime = LocalTime.of(9, 0);
  
  @Builder.Default
  private LocalTime callEndTime = LocalTime.of(22, 0);

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "user_id", nullable = false)
  private User user;

  @PrePersist
  public void generateSessionId() {
    if (this.sessionId == null) {
      this.sessionId = UUID.randomUUID().toString();
    }
  }

  public void updateName(String name) {
    this.name = name;
  }

  public void updateLocation(String location) {
    this.location = location;
  }

  public void updateGreetingVoice(String msg, String url) {
    this.greetingMsg = msg;
    this.greetingVoiceUrl = url;
  }

  public void updateSuspiciousVoice(String msg, String url) {
    this.suspiciousMsg = msg;
    this.suspiciousVoiceUrl = url;
  }

  public void updateLongTermStayVoice(String msg, String url) {
    this.longTermStayMsg = msg;
    this.longTermStayVoiceUrl = url;
  }

  public void updateRealtimeAlarm(Boolean enable) {
    this.enableRealtimeAlarm = enable;
  }

  public void updateCustomerCall(Boolean enable) {
    this.enableCustomerCall = enable;
  }

  public void updateCallStartTime(LocalTime time) {
    this.callStartTime = time;
  }

  public void updateCallEndTime(LocalTime time) {
    this.callEndTime = time;
  }
}
