package com.ssafy.be.domain.event.entity;

import com.ssafy.be.domain.product.entity.Product;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Table(name = "ai_detection_items")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE ai_detection_items SET is_deleted = true WHERE ai_detected_item_id = ?")
@SQLRestriction("is_deleted = false")
public class AiDetectionItem extends BaseEntity {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long aiDetectedItemId;

  @Column(nullable = false)
  private String productName;

  @Column(nullable = false)
  private int count;

  @Column(nullable = false)
  private int aiCount;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "barcode")
  private Product product;

  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "event_id", nullable = false)
  private Event event;

  @Builder
  private AiDetectionItem(String productName, int count, int aiCount, Product product, Event event) {
    this.productName = productName;
    this.count = count;
    this.aiCount = aiCount;
    this.product = product;
    this.event = event;
  }
}
