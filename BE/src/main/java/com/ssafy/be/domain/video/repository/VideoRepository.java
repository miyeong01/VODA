package com.ssafy.be.domain.video.repository;

import com.ssafy.be.domain.video.entity.Video;
import com.ssafy.be.global.common.enums.EventType;
import java.util.List;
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

    // 1. 점주용 영상 목록 조회
    @Query("SELECT DISTINCT v FROM Video v " +
        "LEFT JOIN v.events e " +
        "JOIN FETCH v.camera c " +
        "WHERE c.store.storeId = :storeId " +
        "AND v.startDateTime >= :start AND v.startDateTime <= :end " +
        "AND (CAST(:lastVideoStartTime AS timestamp) IS NULL OR v.startDateTime < :lastVideoStartTime) " +
        "AND (" +
        "   :category IS NULL " +
        "   OR (:category = com.ssafy.be.global.common.enums.EventType.NORMAL AND e.eventId IS NULL) " +
        "   OR (e.category = :category) " +
        ") " +
        "ORDER BY v.startDateTime DESC")
    Slice<Video> findVideosWithSlice(
        @Param("storeId") Long storeId,
        @Param("category") EventType category,
        @Param("start") LocalDateTime start,
        @Param("end") LocalDateTime end,
        @Param("lastVideoStartTime") LocalDateTime lastVideoStartTime, // ID 대신 시간을 받음
        Pageable pageable
    );

    // 2. 통계 조회
    @Query(value = "SELECT " +
        "  COUNT(DISTINCT v.video_id) AS all_count, " +
        "  COUNT(DISTINCT CASE WHEN e.category = 'THEFT' THEN v.video_id END) AS theft_count, " +
        "  COUNT(DISTINCT CASE WHEN e.category = 'MISMATCH' THEN v.video_id END) AS mismatch_count, " +
        "  COUNT(DISTINCT CASE WHEN e.category = 'LONGTERM' THEN v.video_id END) AS longterm_count, " +
        "  COUNT(DISTINCT CASE WHEN e.event_id IS NULL THEN v.video_id END) AS normal_count " +
        "FROM videos v " +
        "LEFT JOIN events e ON v.video_id = e.video_id " +
        "JOIN cameras c ON v.camera_id = c.camera_id " +
        "WHERE c.store_id = :storeId " +
        "AND v.start_date_time >= :start AND v.start_date_time <= :end",
        nativeQuery = true)
    List<Object[]> findStatsByStore(
        @Param("storeId") Long storeId,
        @Param("start") LocalDateTime start,
        @Param("end") LocalDateTime end
    );

    // 3. 영상 상세 조회
    @Query("SELECT v FROM Video v " +
        "LEFT JOIN FETCH v.events e " +
        "JOIN FETCH v.camera c " +
        "JOIN FETCH c.store s " +
        "WHERE v.videoId = :videoId")
    Optional<Video> findVideoWithEvents(@Param("videoId") Long videoId);
}
