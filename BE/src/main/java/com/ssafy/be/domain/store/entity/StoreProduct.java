package com.ssafy.be.domain.store.entity;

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
@Table(name = "store_products")
@Getter
@Builder
@AllArgsConstructor
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE store_products SET is_deleted = true WHERE barcode = ? AND store_id = ?")
@SQLRestriction("is_deleted = false")
public class StoreProduct extends BaseEntity {

  @Builder.Default
  @EmbeddedId
  private StoreProductId id = new StoreProductId();

  @MapsId("barcode")
  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "barcode")
  private Product product;

  @MapsId("storeId")
  @ManyToOne(fetch = FetchType.LAZY)
  @JoinColumn(name = "store_id")
  private Store store;

  @Column(nullable = false)
  private int count;

  // [Factory] 생성 메서드
  public static StoreProduct create(Product product, int count) {
    return StoreProduct.builder()
        .product(product)
        .count(count)
        .build();
  }

  // [연관관계 편의 메서드] Store와 연결
  public void assignStore(Store store) {
    this.store = store;
  }

  // 재고 수량 변경
  public void updateCount(int count) {
    this.count = count;
  }
}
