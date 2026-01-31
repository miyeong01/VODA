import cv2
import os
import json
import threading
import time
import asyncio  # 비동기 API 호출용
import subprocess  # FFmpeg subprocess를 통한 H264 인코딩
from datetime import datetime
from collections import deque

# S3 업로드 및 백엔드 API 연동
from app.services.s3_service import upload_full_session_async, upload_clip_with_thumbnail_and_notify
from app.services.backend_api import notify_video_start, notify_theft_event

class FullSessionRecorder:
    """
    [Main Track] 세션 전체(입장~퇴장)를 녹화하고, 메타데이터(JSON)를 생성합니다.
    """
    def __init__(self, session_id, save_root="result_recordings"):
        self.session_id = session_id
        self.save_dir = os.path.join(save_root, session_id)
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)
            
        self.ffmpeg_process = None  # FFmpeg subprocess (H264 인코딩용)
        self.is_recording = False
        self.event_logs = [] # 메타데이터 저장소
        self.start_time = 0.0
        self.video_path = ""
        self.video_id = None  # 백엔드에서 받은 videoId
        self.frame_count = 0  # 녹화된 총 프레임 수 추적
        self.fps = 10.0       # FPS 저장

    def start_recording(self, width, height, fps=10.0, video_id=None, request_video_id=True):
        """
        녹화 시작
        
        Args:
            width: 프레임 너비
            height: 프레임 높이
            fps: 초당 프레임 수
            video_id: 외부에서 전달받은 videoId (선택)
            request_video_id: Backend API로 videoId를 요청할지 여부 (기본값: True)
        """
        if self.is_recording:
            return
        
        # 1. videoId 설정 (외부에서 전달받거나 API 호출)
        if request_video_id:
            if video_id:
                # inference_pipeline에서 이미 받은 videoId 사용
                self.video_id = video_id
                print(f"✅ [Full] videoId 전달받음: {video_id}")
            else:
                # 백업: 직접 API 호출 (inference_pipeline에서 호출 안 했을 경우)
                print(f"🎬 [Full] 백엔드에 videoId 요청 중...")
                self.video_id = asyncio.run(notify_video_start(
                    session_id=self.session_id,
                    camera_role="MAIN_HALL"
                ))
            
            if not self.video_id:
                print(f"❌ [Full] videoId를 받지 못했지만 로컬 녹화는 계속 진행합니다.")
                print(f"⚠️ [Full] S3 업로드 및 Backend 알림은 생략됩니다.")
        else:
            # videoId 요청 비활성화 (키오스크 녹화 등)
            self.video_id = video_id  # None일 수 있음
            if not self.video_id:
                print(f"ℹ️ [Full] videoId 없이 로컬 녹화만 수행합니다.")
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.video_path = os.path.join(self.save_dir, f"{self.session_id}_full_{timestamp}.mp4")
        
        # FFmpeg subprocess로 H264 인코딩
        # libx264: 웹 브라우저 호환 (Chrome, Safari, Firefox)
        self.ffmpeg_process = subprocess.Popen([
            'ffmpeg', '-y',
            '-f', 'rawvideo',
            '-vcodec', 'rawvideo',
            '-s', f'{int(width)}x{int(height)}',
            '-pix_fmt', 'bgr24',
            '-r', str(fps),
            '-i', '-',  # stdin
            '-an',  # no audio
            '-vcodec', 'libx264',
            '-preset', 'ultrafast',
            '-pix_fmt', 'yuv420p',
            self.video_path
        ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        
        self.is_recording = True
        self.start_time = time.time()
        self.fps = fps  # FPS 저장
        
        # 시작 로그
        self.add_event("session_start", {"timestamp": self.start_time, "videoId": self.video_id})
        print(f"🎥 [Full] 세션 녹화 시작 (videoId: {self.video_id}): {self.video_path}")


    def write_frame(self, frame):
        if self.is_recording and self.ffmpeg_process is not None:
            try:
                self.ffmpeg_process.stdin.write(frame.tobytes())
                self.frame_count += 1
            except BrokenPipeError:
                print("⚠️ [Full] FFmpeg 프로세스가 예기치 않게 종료되었습니다")
                self.is_recording = False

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

    def stop_recording(self, auto_upload=True):
        if not self.is_recording:
            return None, None

        self.is_recording = False
        if self.ffmpeg_process:
            self.ffmpeg_process.stdin.close()
            self.ffmpeg_process.wait()
            self.ffmpeg_process = None
            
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
        
        # S3 업로드 + 백엔드 API 호출 (비동기)
        if auto_upload and self.video_id:
            # duration 계산 (초 → 밀리초)
            duration_ms = int((time.time() - self.start_time) * 1000)
            
            threading.Thread(
                target=upload_full_session_async,
                args=(self.video_path, json_path, self.session_id, self.video_id, duration_ms)
            ).start()
        else:
            print(f"⚠️ [Full] videoId가 없어 S3 업로드 및 API 호출 생략")
        
        return self.video_path, json_path


class RealTimeClipRecorder:
    """
    [Fast Track] 항상 최근 N초를 메모리에 기억하다가, 이벤트 발생 시 즉시 파일로 저장합니다.
    """
    def __init__(self, buffer_seconds=10, fps=10, save_root="temp_clips"):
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


    def trigger_alert(self, session_id, video_id, event_type="theft", state=None):
        """현재 버퍼 내용을 파일로 저장"""
        now = time.time()
        if now - self.last_alert_time < self.COOLDOWN:
            return None # 쿨다운 중

        self.last_alert_time = now
        
        # ==========================================
        # [NEW] Backend API: 절도 이벤트 알림
        # ==========================================
        if state and state.current_video_id:
            try:
                # AI 점수 계산 (inference_history에서 추출 또는 기본값)
                if hasattr(state, 'inference_history') and len(state.inference_history) > 0:
                    confidence = sum(state.inference_history) / len(state.inference_history)
                    ai_score = int(confidence * 100)
                else:
                    ai_score = 80  # 기본값
                
                event_id = asyncio.run(notify_theft_event(
                    video_id=state.current_video_id,
                    session_id=session_id,
                    camera_role=state.camera_role,
                    ai_score=ai_score
                ))
                
                if event_id:
                    state.current_theft_event_id = event_id
                    print(f"✅ [CACHE] eventId={event_id} cached")
                else:
                    print(f"⚠️ [API] Failed to get eventId")
            except Exception as e:
                print(f"❌ [API] notify_theft_event failed: {e}")
        elif state:
            print(f"⚠️ [API] videoId not found in state, skipping theft event notification")
        
        # 파일명 생성
        ts = datetime.now().strftime("%H%M%S")
        filename = f"alert_{session_id}_{event_type}_{ts}.mp4"
        filepath = os.path.join(self.save_root, filename)
        
        # 별도 스레드에서 저장 (메인 로직 안 멈추게)
        # deque는 thread-safe 하지 않을 수 있으므로 list로 복사해서 넘김
        frames_snapshot = list(self.buffer)
        
        threading.Thread(
            target=self._save_task,
            args=(filepath, frames_snapshot, session_id, video_id)  # video_id 추가
        ).start()
        
        return filepath

    def _save_task(self, filepath, frames, session_id, video_id):
        if not frames: return
        
        h, w = frames[0].shape[:2]
        # H.264 코덱 사용 (웹 브라우저 호환)
        fourcc = cv2.VideoWriter_fourcc(*'avc1')
        out = cv2.VideoWriter(filepath, fourcc, self.fps, (w, h))
        
        for f in frames:
            out.write(f)
        out.release()
        
        print(f"🚨 [Clip] 긴급 알림 영상 생성: {filepath}")
        
        # 썸네일 생성 + S3 업로드 + 백엔드 절도 이벤트 API 호출 (비동기)
        threading.Thread(
            target=upload_clip_with_thumbnail_and_notify,
            args=(filepath, session_id, video_id)
        ).start()