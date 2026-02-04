import time
import logging
from collections import deque
import threading
import cv2
import os
import datetime

logger = logging.getLogger(__name__)

# [핵심 1] 이벤트 판단 로직 (Debouncing State Machine)
class EventStateManager:
    def __init__(self, confirm_frames=5, patience_frames=30):
        """
        confirm_frames: 몇 프레임 연속 감지되어야 '진짜'로 인정할지
        patience_frames: 감지가 끊겨도 몇 프레임까지 기다려줄지 (쿨다운)
        """
        self.confirm_thresh = confirm_frames
        self.patience_thresh = patience_frames
        
        self.consecutive_cnt = 0  # 연속 감지 카운트
        self.missing_cnt = 0      # 미감지 카운트
        self.is_active = False    # 현재 이벤트 진행 중 여부
        
        # 이벤트 구간 타임스탬프
        self.start_time = 0.0
        self.end_time = 0.0

    def update(self, is_detected: bool, current_time: float):
        """
        매 프레임마다 호출되어 상태를 갱신하고,
        이벤트의 시작(Start)과 종료(End) 시그널을 반환함.
        Return: (status_changed, current_state)
        """
        event_signal = None # 'start', 'end', or None

        if is_detected:
            self.missing_cnt = 0
            self.consecutive_cnt += 1
            
            # [진입 조건] 확정 임계값 도달 & 아직 활성화 안 됨
            if self.consecutive_cnt >= self.confirm_thresh and not self.is_active:
                self.is_active = True
                # 이벤트 시작 시간은 '확정된 순간'보다 조금 앞(buffer 고려)으로 잡는 게 좋지만
                # 여기서는 로직상 현재 시간으로 기록하고, 버퍼에서 뺄 때 여유를 둠.
                self.start_time = current_time
                event_signal = 'start'
                logger.info(f"🔥 이벤트 확정! (연속 {self.consecutive_cnt}회 감지)")

        else: # 감지 안 됨
            self.consecutive_cnt = 0 # 연속 카운트 초기화
            
            if self.is_active:
                self.missing_cnt += 1
                
                # [종료 조건] 인내심 한계 도달
                if self.missing_cnt > self.patience_thresh:
                    self.is_active = False
                    self.end_time = current_time
                    event_signal = 'end'
                    logger.info(f"❄️ 이벤트 종료 (미감지 {self.missing_cnt}회 초과)")

        return event_signal

# [핵심 2] 메모리 링 버퍼 (데이터 저장소)
class MemoryBuffer:
    def __init__(self, max_seconds=300, fps=30):
        """
        max_seconds: 최대 보관 시간 (예: 5분 = 300초)
        MVP에서는 '전체 영상' 대신 이 버퍼가 블랙박스 역할을 함.
        """
        self.maxlen = max_seconds * fps
        # 저장 데이터: (timestamp, frame) 튜플
        self.buffer = deque(maxlen=self.maxlen)

    def put(self, frame, timestamp):
        self.buffer.append((timestamp, frame))

    def get_range(self, start_ts, end_ts):
        """
        start_ts ~ end_ts 사이의 프레임만 추출하여 리스트로 반환
        """
        clips = []
        # 덱(deque)은 슬라이싱이 안 되므로 순회해야 함 (최적화 포인트지만 MVP엔 충분)
        # 팁: list(self.buffer)는 순간 스냅샷을 만드므로 Thread-Safe에 유리함
        snapshot = list(self.buffer)
        
        for ts, frm in snapshot:
            if start_ts <= ts <= end_ts:
                clips.append(frm)
        
        return clips