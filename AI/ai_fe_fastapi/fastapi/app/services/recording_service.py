import cv2
import os
import json
import threading
import time
from datetime import datetime
from collections import deque

class FullSessionRecorder:
    """
    [Main Track] 세션 전체(입장~퇴장)를 녹화하고, 메타데이터(JSON)를 생성합니다.
    """
    def __init__(self, session_id, save_root="result_recordings"):
        self.session_id = session_id
        self.save_dir = os.path.join(save_root, session_id)
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)
            
        self.writer = None
        self.is_recording = False
        self.event_logs = [] # 메타데이터 저장소
        self.start_time = 0.0
        self.video_path = ""
        self.frame_count = 0  # [추가] 녹화된 총 프레임 수 추적
        self.fps = 30.0       # [추가] FPS 저장

    def start_recording(self, width, height, fps=30.0):
        if self.is_recording:
            return
        
        self.fps = fps
        self.frame_count = 0  # 시작할 때 0으로 초기화
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.video_path = os.path.join(self.save_dir, f"{self.session_id}_full_{timestamp}.mp4")
        
        # 코덱 설정 (mp4v 또는 avc1)
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.writer = cv2.VideoWriter(self.video_path, fourcc, fps, (int(width), int(height)))
        
        self.is_recording = True
        self.start_time = time.time()
        
        # 시작 로그
        self.add_event("session_start", {"timestamp": self.start_time})
        print(f"🎥 [Full] 세션 녹화 시작: {self.video_path}")

    def write_frame(self, frame):
        if self.is_recording and self.writer is not None:
            self.writer.write(frame)
            self.frame_count += 1

    def add_event(self, event_type, metadata=None):
        """도난 등 이벤트 발생 시 메타데이터에 기록"""
        if not self.is_recording:
            return
        

        # 현재까지 쌓인 프레임 수 기준으로 초(second) 계산
        if self.fps > 0:
            video_relative_time = self.frame_count / self.fps
        else:
            video_relative_time = 0.0
            
        event_record = {
            "type": event_type,
            "relative_time": round(video_relative_time, 2), # 영상 시작 후 몇 초 시점인지
            "absolute_time": time.time(),
            "details": metadata or {}
        }
        self.event_logs.append(event_record)

    def stop_recording(self):
        if not self.is_recording:
            return None, None

        self.is_recording = False
        if self.writer:
            self.writer.release()
            self.writer = None
            
        # 종료 로그
        self.add_event("session_end", {"timestamp": time.time()})
        
        # 메타데이터 JSON 파일 저장
        json_path = self.video_path.replace(".mp4", ".json")
    
        video_duration = 0.0
        if self.fps > 0:
            video_duration = self.frame_count / self.fps

        meta_content = {
            "session_id": self.session_id,
            "start_time": self.start_time,
            "duration": round(video_duration, 2), # [수정] 실제 영상 길이 저장 (예: 21.0초)
            "events": self.event_logs
        }
        
        with open(json_path, "w", encoding='utf-8') as f:
            json.dump(meta_content, f, indent=4, ensure_ascii=False)
            
        print(f"💾 [Full] 세션 녹화 종료 및 메타데이터 저장 완료")
        
        # [TODO] 여기서 비동기 S3 업로드 함수 호출 (self.video_path, json_path)
        # threading.Thread(target=upload_to_s3, args=(self.video_path,)).start()

        return self.video_path, json_path


class RealTimeClipRecorder:
    """
    [Fast Track] 항상 최근 N초를 메모리에 기억하다가, 이벤트 발생 시 즉시 파일로 저장합니다.
    """
    def __init__(self, buffer_seconds=10, fps=30, save_root="temp_clips"):
        self.maxlen = buffer_seconds * fps
        self.buffer = deque(maxlen=self.maxlen)
        self.fps = fps
        self.save_root = save_root
        
        if not os.path.exists(save_root):
            os.makedirs(save_root)
            
        # 쿨다운 (알림 중복 방지)
        self.last_alert_time = 0
        self.COOLDOWN = 10 

    def update_frame(self, frame):
        """메모리 버퍼 갱신 (가장 오래된 프레임 자동 삭제됨)"""
        self.buffer.append(frame)

    def trigger_alert(self, session_id, event_type="theft"):
        """현재 버퍼 내용을 파일로 저장"""
        now = time.time()
        if now - self.last_alert_time < self.COOLDOWN:
            return None # 쿨다운 중

        self.last_alert_time = now
        
        # 파일명 생성
        ts = datetime.now().strftime("%H%M%S")
        filename = f"alert_{session_id}_{event_type}_{ts}.mp4"
        filepath = os.path.join(self.save_root, filename)
        
        # 별도 스레드에서 저장 (메인 로직 안 멈추게)
        # deque는 thread-safe 하지 않을 수 있으므로 list로 복사해서 넘김
        frames_snapshot = list(self.buffer)
        
        threading.Thread(
            target=self._save_task,
            args=(filepath, frames_snapshot)
        ).start()
        
        return filepath

    def _save_task(self, filepath, frames):
        if not frames: return
        
        h, w = frames[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(filepath, fourcc, self.fps, (w, h))
        
        for f in frames:
            out.write(f)
        out.release()
        
        print(f"🚨 [Clip] 긴급 알림 영상 생성: {filepath}")
        
        # [TODO] S3 업로드 및 Push 알림 발송