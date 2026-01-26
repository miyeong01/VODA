package com.ssafy.be.domain.store.entity;

import com.ssafy.be.domain.user.entity.User;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import lombok.AccessLevel;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.time.LocalTime;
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

  @Column(nullable = false, unique = true)
  @Builder.Default
  private String sessionId = UUID.randomUUID().toString();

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

  @Column(length = 1023)
  private String greetingVoiceUrl;

  @Column(length = 1023)
  private String suspiciousVoiceUrl;

  @Column(length = 1023)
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

  @Builder.Default
  @OneToMany(mappedBy = "store", cascade = CascadeType.ALL, orphanRemoval = true)
  private List<StoreProduct> storeProducts = new ArrayList<>();

  @Builder
  private Store(User user, String name, String location) {
    this.user = user;
    this.name = name;
    this.location = location;
  }

  public static Store create(User user, String name, String location) {
    return Store.builder()
        .user(user)
        .name(name)
        .location(location)
        .build();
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
