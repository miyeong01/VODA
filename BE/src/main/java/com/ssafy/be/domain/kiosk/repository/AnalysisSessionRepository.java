package com.ssafy.be.domain.kiosk.repository;

import com.ssafy.be.domain.kiosk.entity.AnalysisSession;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface AnalysisSessionRepository extends JpaRepository<AnalysisSession, String> {

  Optional<AnalysisSession> findBySessionId(String sessionId);
}
