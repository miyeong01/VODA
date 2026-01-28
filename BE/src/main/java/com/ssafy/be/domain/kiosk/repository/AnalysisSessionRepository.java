package com.ssafy.be.domain.kiosk.repository;

import com.ssafy.be.domain.kiosk.entity.AnalysisSession;
import com.ssafy.be.domain.kiosk.entity.AnalysisStatus;
import com.ssafy.be.domain.store.entity.Store;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface AnalysisSessionRepository extends JpaRepository<AnalysisSession, String> {

  Optional<AnalysisSession> findBySessionId(String sessionId);

  Optional<AnalysisSession> findTopByStoreAndStatusInOrderByCreatedAtDesc(Store store, List<AnalysisStatus> statuses);
}
