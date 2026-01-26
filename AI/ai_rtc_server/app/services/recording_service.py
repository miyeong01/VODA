import cv2
import threading
import os
import time
import datetime
from app.core.event_logic import EventStateManager, MemoryBuffer

class SmartRecorderService:
    def __init__(self, save_dir="recordings"):
        self.save_dir = save_dir
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        # 1. 컴포넌트 초기화
        self.buffer = MemoryBuffer(max_seconds=60, fps=30) # 1분 버퍼 (MVP용)
        self.state_manager = EventStateManager(confirm_frames=5, patience_frames=30)
        
        # 이벤트 앞뒤 여유 시간 (Padding) - 중요!
        self.PRE_EVENT_PADDING = 5.0  # 이벤트 발생 5초 전부터
        self.POST_EVENT_PADDING = 2.0 # 이벤트 종료 2초 후까지

    def process_frame(self, frame, is_detected: bool):
        """
        Main Loop에서 호출하는 유일한 함수
        """
        current_time = time.time()
        
        # 1. 무조건 버퍼에 넣는다 (블랙박스)
        self.buffer.put(frame, current_time)

        # 2. 상태 업데이트 및 시그널 확인
        signal = self.state_manager.update(is_detected, current_time)

        # 3. 시그널 처리
        if signal == 'end':
            # 이벤트가 끝났으므로 저장 작업 시작 (비동기)
            # 저장 구간: (시작 - 5초) ~ (끝)
            start_ts = self.state_manager.start_time - self.PRE_EVENT_PADDING
            end_ts = self.state_manager.end_time
            
            self._trigger_save_thread(start_ts, end_ts)

    def _trigger_save_thread(self, start_ts, end_ts):
        """저장 스레드 실행"""
        threading.Thread(
            target=self._save_task,
            args=(start_ts, end_ts)
        ).start()

    def _save_task(self, start_ts, end_ts):
        """실제 파일 쓰기 (백그라운드)"""
        print(f"💾 저장 작업 시작... ({datetime.datetime.fromtimestamp(start_ts)} ~ )")
        
        clips = self.buffer.get_range(start_ts, end_ts)
        
        if not clips:
            print("⚠️ 저장할 프레임이 없습니다 (버퍼 만료 가능성).")
            return

        # 파일명 생성
        timestamp_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"event_{timestamp_str}.mp4"
        filepath = os.path.join(self.save_dir, filename)

        # VideoWriter 설정
        h, w = clips[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(filepath, fourcc, 30, (w, h))

        # 쓰기
        for frame in clips:
            out.write(frame)
        
        out.release()
        print(f"✅ 저장 완료: {filepath} (프레임 수: {len(clips)})")