package com.ssafy.be.domain.video.controller;

import com.ssafy.be.domain.video.dto.request.VideoListRequest;
import com.ssafy.be.domain.video.dto.response.VideoDetailResponse;
import com.ssafy.be.domain.video.dto.response.VideoListResponse;
import com.ssafy.be.domain.video.dto.response.VideoStatsResponse;
import com.ssafy.be.domain.video.service.VideoService;
import com.ssafy.be.global.common.template.ResTemplate;
import jakarta.validation.Valid;
import java.time.LocalDate;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/videos")
@RequiredArgsConstructor
public class VideoController {

  private final VideoService videoService;

  /**
   *  영상 기록 목록 조회 API
   */
  @GetMapping("/stores/{storeId}")
  public ResTemplate<VideoListResponse> getVideoRecords(
      @AuthenticationPrincipal Long userId,
      @PathVariable Long storeId,
      @Valid @ModelAttribute VideoListRequest request
  ) {
    VideoListResponse response = videoService.getVideoRecords(userId, storeId, request);

    return ResTemplate.success(
        HttpStatus.OK,
        "영상 기록 조회가 완료되었습니다.",
        response
    );
  }

  /**
   * 영상 기록 통계 조회 API
   */
  @GetMapping("/stores/{storeId}/stats")
  public ResTemplate<VideoStatsResponse> getVideoStats(
      @AuthenticationPrincipal Long userId,
      @PathVariable Long storeId,
      @RequestParam(required = false) @DateTimeFormat(pattern = "yyyy-MM-dd") LocalDate startDate,
      @RequestParam(required = false) @DateTimeFormat(pattern = "yyyy-MM-dd") LocalDate endDate
  ) {
    VideoStatsResponse response = videoService.getVideoStats(userId, storeId, startDate, endDate);

    return ResTemplate.success(
        HttpStatus.OK,
        "영상 기록 유형별 통계 조회가 완료되었습니다.",
        response
    );
  }

  /**
   * 영상 기록 상세 조회 API
   */
  @GetMapping("/{videoId}")
  public ResTemplate<VideoDetailResponse> getVideoDetail(
      @AuthenticationPrincipal Long userId,
      @PathVariable Long videoId
  ) {
    VideoDetailResponse response = videoService.getVideoDetail(userId, videoId);

    return ResTemplate.success(
        HttpStatus.OK,
        "영상 기록 상세 조회가 완료되었습니다.",
        response
    );
  }
}
