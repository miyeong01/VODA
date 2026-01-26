package com.ssafy.be.domain.store.entity;

import com.ssafy.be.domain.product.entity.Product;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Table(name = "store_products")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE store_products SET is_deleted = true WHERE barcode = ? AND store_id = ?")
@SQLRestriction("is_deleted = false")
public class StoreProduct extends BaseEntity {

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
}
