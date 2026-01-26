package com.ssafy.be.domain.event.entity;

import com.ssafy.be.domain.product.entity.Product;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Table(name = "ai_detection_items")
@Getter
@Builder
@AllArgsConstructor
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE ai_detection_items SET is_deleted = true WHERE ai_detected_item_id = ?")
@SQLRestriction("is_deleted = false")
public class AiDetectionItem extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long aiDetectedItemId;

  @Column(nullable = false)
  private int count;

  @Column(nullable = false)
  private int aiCount;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "barcode", nullable = false)
  private Product product;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "event_id", nullable = false)
  private Event event;

  // [Factory] 생성 메서드 (아직 Event는 모름)
  public static AiDetectionItem create(Product product, int count, int aiCount) {
    return AiDetectionItem.builder()
        .product(product)
        .count(count)
        .aiCount(aiCount)
        .build();
  }

  // [연관관계 편의 메서드] Event가 호출해서 관계를 맺어줌
  public void assignEvent(Event event) {
    this.event = event;
  }
}
