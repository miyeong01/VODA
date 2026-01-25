package com.ssafy.be.domain.store.entity;

import com.ssafy.be.domain.user.entity.User;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import java.util.UUID;
import lombok.AccessLevel;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.time.LocalTime;
<<<<<<< HEAD
import java.util.UUID;

=======
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;
>>>>>>> origin/develop
import org.springframework.cglib.core.Local;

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

<<<<<<< HEAD
  @Column(nullable = false, unique = true, length = 36)
  private String sessionUuid;
=======
  @Column(nullable = false, unique = true)
  @Builder.Default
  private String sessionId = UUID.randomUUID().toString();
>>>>>>> origin/develop

  @Column(nullable = false, length = 50)
  private String name;

  @Column(nullable = false, length = 100)
  private String location;

  @Builder.Default
  private String greetingMsg = "";

  @Builder.Default
  private String suspiciousMsg = "";

  @Builder.Default
  private String longTermStayMsg = "";

  @Column(length = 500)
  private String greetingVoiceUrl;

  @Column(length = 500)
  private String suspiciousVoiceUrl;

  @Column(length = 500)
  private String longTermStayVoiceUrl;

  @Builder.Default
  @Column(nullable = false)
  private boolean enableRealtimeAlarm = true;

  @Builder.Default
  @Column(nullable = false)
  private boolean enableCustomerCall = false;

  private LocalTime callStartTime;
  private LocalTime callEndTime;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "user_id", nullable = false)
  private User user;

  @PrePersist
  public void generateSessionUuid() {
    if (this.sessionUuid == null) {
      this.sessionUuid = UUID.randomUUID().toString();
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
