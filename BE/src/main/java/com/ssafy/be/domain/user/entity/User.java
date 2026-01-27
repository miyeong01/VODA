package com.ssafy.be.domain.user.entity;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import lombok.*;

import java.util.ArrayList;
import java.util.List;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Builder
@Entity
@Table(name = "users")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@AllArgsConstructor
@SQLDelete(sql = "UPDATE users SET is_deleted = true WHERE user_id = ?")
@SQLRestriction("is_deleted = false")
public class User extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long userId;

  @Column(nullable = false)
  private String email;

  @Column(nullable = false)
  private String password;

  @Column(nullable = false, length = 50)
  private String name;

  @Column(nullable = false, length = 20)
  private String phoneNumber;

  @Builder.Default
  @Column(nullable = false)
  private boolean serviceAgree = false;

  @Builder.Default
  @Column(nullable = false)
  private boolean personalInfoAgree = false;

  @Builder.Default
  @OneToMany(mappedBy = "user")
  private List<Store> stores = new ArrayList<>();

  @Column(length = 500)
  private String refreshToken;

  @OneToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "main_store_id")
  private Store mainStore;

  public static User create(String email, String password, String name, String phoneNumber,
      boolean serviceAgree, boolean personalInfoAgree) {
    return User.builder()
        .email(email)
        .password(password) // 암호화된 비밀번호가 들어와야 함
        .name(name)
        .phoneNumber(phoneNumber)
        .serviceAgree(serviceAgree)
        .personalInfoAgree(personalInfoAgree)
        .build();
  }

  public void updateRefreshToken(String refreshToken) {
    this.refreshToken = refreshToken;
  }

  public void updateMainStore(Store store) { this.mainStore = store; }
}
