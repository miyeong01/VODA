package com.ssafy.be.domain.kiosk.entity;

import com.ssafy.be.domain.store.entity.Store;
import com.ssafy.be.global.common.entity.BaseEntity;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "kiosks")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class Kiosk extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long kioskId;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "store_id", nullable = false)
    private Store store;

    @Column(nullable = false, unique = true)
    private String serialNumber;

    @Builder
    public Kiosk(Store store, String serialNumber) {
        this.store = store;
        this.serialNumber = serialNumber;
    }
}
