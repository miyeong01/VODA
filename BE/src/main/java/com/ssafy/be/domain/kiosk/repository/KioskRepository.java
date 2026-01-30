package com.ssafy.be.domain.kiosk.repository;

import com.ssafy.be.domain.kiosk.entity.Kiosk;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface KioskRepository extends JpaRepository<Kiosk, Long> {
    Optional<Kiosk> findBySerialNumber(String serialNumber);
}
