import cv2
import time
import os
import threading
import datetime
from collections import deque

class SmartRecorder:
    def __init__(self, save_dir="recordings", buffer_seconds=30):
        self.save_dir = save_dir
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        # 1. 메모리 링 버퍼 (최근 30초 영상만 메모리에 보관)
        # 저장 데이터: (timestamp, frame) 튜플
        # 30fps 기준 30초 = 약 900장 (해상도에 따라 RAM 사용량 주의)
        self.buffer_maxlen = 30 * 30 
        self.frame_buffer = deque(maxlen=self.buffer_maxlen)

        # 2. 이벤트 상태 관리 (Debouncing)
        self.is_event_active = False
        self.consecutive_detect = 0  # 연속 감지 횟수 (오탐 방지)
        self.missing_count = 0       # 미감지 횟수 (깜빡임 방지)
        
        self.event_start_time = 0
        self.event_end_time = 0

        # 임계값 설정
        self.CONFIRM_THRESHOLD = 5   # 5프레임 연속 감지 시 이벤트 시작
        self.PATIENCE_THRESHOLD = 30 # 30프레임(약 1초) 동안 안 보여도 이벤트 유지

    def process_frame(self, frame, is_detected: bool):
        """
        메인 루프에서 매 프레임마다 호출
        frame: 이미지 데이터
        is_detected: YOLO가 '절도'라고 판단했는지 여부 (True/False)
        """
        current_time = time.time()
        
        # 1. 버퍼에 저장 (Time, Frame)
        self.frame_buffer.append((current_time, frame))

        # 2. 상태 머신 (State Machine) 로직
        if is_detected:
            self.missing_count = 0
            self.consecutive_detect += 1
            
            # 확정 임계값을 넘으면 이벤트 시작
            if self.consecutive_detect >= self.CONFIRM_THRESHOLD and not self.is_event_active:
                print(f"🔴 이벤트 확정! (Start Time: {current_time})")
                self.is_event_active = True
                self.event_start_time = current_time - 5.0 # 이벤트 발생 5초 전부터 저장
        
        else: # 감지 안됨
            self.consecutive_detect = 0
            
            if self.is_event_active:
                self.missing_count += 1
                
                # 인내심(Patience) 한계를 넘으면 이벤트 종료로 간주
                if self.missing_count > self.PATIENCE_THRESHOLD:
                    print(f"🟢 이벤트 종료. 클립 저장 시작...")
                    self.is_event_active = False
                    self.event_end_time = current_time
                    
                    # [비동기 저장] 메인 스레드 멈춤 방지를 위해 별도 스레드로 저장
                    threading.Thread(
                        target=self._save_clip,
                        args=(self.event_start_time, self.event_end_time)
                    ).start()

    def _save_clip(self, start_ts, end_ts):
        """
        메모리 버퍼를 뒤져서 start_ts ~ end_ts 사이의 영상을 파일로 저장
        """
        filename = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_theft.mp4")
        filepath = os.path.join(self.save_dir, filename)
        
        # 버퍼 스냅샷 (Thread-safe하게 복사)
        snapshot = list(self.frame_buffer)
        
        clip_frames = []
        for ts, frame in snapshot:
            if start_ts <= ts <= end_ts:
                clip_frames.append(frame)
        
        if not clip_frames:
            print("⚠️ 저장할 프레임이 없습니다.")
            return

        # 영상 저장
        h, w = clip_frames[0].shape[:2]
        out = cv2.VideoWriter(filepath, cv2.VideoWriter_fourcc(*'mp4v'), 30, (w, h))
        
        for frame in clip_frames:
            out.write(frame)
        
        out.release()
        print(f"💾 클립 저장 완료: {filepath}")