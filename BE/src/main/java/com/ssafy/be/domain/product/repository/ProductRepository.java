package com.ssafy.be.domain.product.repository;

import com.ssafy.be.domain.product.entity.Product;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface ProductRepository extends JpaRepository<Product, String> {

  Optional<Product> findByName(String name);

  Slice<Product> findByNameContaining(String keyword, Pageable pageable);
}
