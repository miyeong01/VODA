package com.ssafy.be.domain.product.entity;

import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SQLDelete;
import org.hibernate.annotations.SQLRestriction;

@Entity
@Table(name = "products")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SQLDelete(sql = "UPDATE products SET is_deleted = true WHERE barcode = ?")
@SQLRestriction("is_deleted = false")
public class Product extends BaseEntity {

  @Id
  @Column(length = 50)
  private String barcode;

  @Column(nullable = false)
  private String name;
}