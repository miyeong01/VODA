package com.ssafy.be.domain.event.dto.request;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
@AllArgsConstructor
public class ErrorReportRequest {
  private Boolean errorCheck;
  private String errorComment;
}
