package com.ssafy.be.domain.video.repository;

import com.ssafy.be.domain.video.entity.Video;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.data.jpa.repository.JpaRepository;

import java.time.LocalDateTime;
import java.util.Optional;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface VideoRepository extends JpaRepository<Video, Long> {

    // 중복 저장 방지 - AI가 리포트를 보냈을 때, 이 영상이 이미 DB에 있는지 확인합니다.
    Optional<Video> findByVideoUrl(String videoUrl);

    // 점주용 영상 목록 조회
    @Query("SELECT DISTINCT v FROM Video v " +
        "LEFT JOIN v.events e " +
        "JOIN FETCH v.camera c " +
        "WHERE c.store.storeId = :storeId " +
        "AND v.startDateTime >= :start AND v.startDateTime <= :end " +
        "AND (:lastVideoId IS NULL OR v.videoId < :lastVideoId) " +
        "AND (:type = 'ALL' " +
        "     OR (:type = 'NORMAL' AND e.eventId IS NULL) " +
        "     OR (e.category = :category)) " +
        "ORDER BY v.videoId DESC")
    Slice<Video> findVideosWithSlice(
        @Param("storeId") Long storeId,
        @Param("type") String type,
        @Param("category") String category, // Enum.name()으로 전달
        @Param("start") LocalDateTime start,
        @Param("end") LocalDateTime end,
        @Param("lastVideoId") Long lastVideoId,
        Pageable pageable
    );
}
