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

        # 1. [YOLO용] 고객 입장 관리 매니저
        # 특징: 사람이 잠깐 가려져도 끊기면 안 됨 -> patience를 길게(예: 10초=300프레임)
        self.session_manager = EventStateManager(confirm_frames=5, patience_frames=300)

        # 2. [TSM용] 절도 감지 매니저
        # 특징: 행동은 순식간임 -> patience를 짧게(예: 2초=60프레임)
        self.theft_manager = EventStateManager(confirm_frames=3, patience_frames=60)


    def process_frame(self, frame, yolo_detected: bool, tsm_detected: bool):
        current_time = time.time()
        
        # 1. 무조건 버퍼 저장 (블랙박스 역할)
        self.buffer.put(frame, current_time)

        # ====================================================
        # [Case A] YOLO 로직: 고객 입장/퇴장 관리 (전체 녹화 개념)
        # ====================================================
        session_signal = self.session_manager.update(yolo_detected, current_time)
        
        if session_signal == 'start':
            print("👋 고객 입장! (메인 녹화 시작 로직 연결 가능)")
            # self.start_full_recording() # 전체 녹화 파일 생성
            
        elif session_signal == 'end':
            print("👋 고객 퇴장! (메인 녹화 종료)")
            # self.stop_full_recording() # 전체 녹화 파일 닫기


        # ====================================================
        # [Case B] TSM 로직: 절도 클립 저장 (이벤트 덤프)
        # ====================================================
        # 여기서는 is_detected 자리에 'tsm_detected'가 들어갑니다.
        theft_signal = self.theft_manager.update(tsm_detected, current_time)

        if theft_signal == 'end':
            # 절도 상황이 종료되었다고 판단되면 버퍼에서 잘라서 저장
            print("🚨 절도 상황 종료 -> 클립 생성 중...")
            
            # TSM 매니저가 기억하는 시작/끝 시간을 가져옴
            start_ts = self.theft_manager.start_time - 5.0 # 5초 전부터
            end_ts = self.theft_manager.end_time
            
            self._trigger_save_thread(start_ts, end_ts, event_type="theft")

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