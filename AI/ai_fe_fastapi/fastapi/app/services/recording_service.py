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
        
        # 비동기 프레임 쓰기용 큐 및 스레드
        from queue import Queue
        self.frame_queue = Queue(maxsize=30)  # 최대 30프레임 버퍼
        self.writer_thread = None
        self.writer_running = False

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
        
        # 1. videoId 설정 (외부에서 전달받음)
        if request_video_id:
            self.video_id = video_id  # 외부에서 전달받은 값 사용
            if not self.video_id:
                print(f"⚠️ [Full] videoId를 받지 못했지만 로컬 녹화는 계속 진행합니다.")
                print(f"⚠️ [Full] S3 업로드 및 Backend 알림은 생략됩니다.")
        else:
            # videoId 요청 비활성화 (키오스크 녹화 등)
            self.video_id = video_id  # None일 수 있음
            if not self.video_id:
                print(f"ℹ️ [Full] videoId 없이 로컬 녹화만 수행합니다.")
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.video_path = os.path.join(self.save_dir, f"{self.session_id}_full_{timestamp}.mp4")
        
        # [수정] 너비와 높이를 무조건 짝수(2의 배수)로 맞춤 (H.264/YUV420p 필수)
        width = int(width)
        height = int(height)
        
        if width % 2 != 0:
            width -= 1
            print(f"⚠️ [Full] 너비가 홀수여서 {width+1} → {width}로 조정")
        if height % 2 != 0:
            height -= 1
            print(f"⚠️ [Full] 높이가 홀수여서 {height+1} → {height}로 조정")
            
        self.width = width   # 저장 (write_frame에서 사용)
        self.height = height
        
        # FFmpeg subprocess로 H264 인코딩
        # GPU (h264_nvenc) 우선 시도, 실패 시 CPU (libx264) fallback
        gpu_success = False
        
        try:
            # GPU 인코딩 시도 (NVENC)
            self.ffmpeg_process = subprocess.Popen([
                'ffmpeg', '-y',
                '-f', 'rawvideo',
                '-vcodec', 'rawvideo',
                '-s', f'{self.width}x{self.height}',  # 정규화된 짝수 해상도 사용
                '-pix_fmt', 'bgr24',
                '-r', str(fps),
                '-i', '-',  # stdin
                '-an',  # no audio
                '-vcodec', 'h264_nvenc',  # GPU 인코더
                '-pix_fmt', 'yuv420p',
                self.video_path
            ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10**8)  # 100MB 버퍼
            
            # 잠시 대기 후 프로세스 상태 확인
            import time
            time.sleep(0.1)
            
            if self.ffmpeg_process.poll() is None:
                gpu_success = True
                print(f"✅ [Full] GPU(NVENC) 인코딩 사용")
            else:
                raise Exception("GPU encoding failed to start")
                
        except Exception as e:
            # GPU 실패 시 CPU fallback
            print(f"⚠️ [Full] GPU 인코딩 실패, CPU로 fallback: {e}")
            self.ffmpeg_process = subprocess.Popen([
                'ffmpeg', '-y',
                '-f', 'rawvideo',
                '-vcodec', 'rawvideo',
                '-s', f'{self.width}x{self.height}',  # 정규화된 짝수 해상도 사용
                '-pix_fmt', 'bgr24',
                '-r', str(fps),
                '-i', '-',  # stdin
                '-an',  # no audio
                '-vcodec', 'libx264',  # CPU 인코더
                '-pix_fmt', 'yuv420p',
                self.video_path
            ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10**8)  # 100MB 버퍼
            print(f"✅ [Full] CPU(libx264) 인코딩 사용")
        
        self.is_recording = True
        self.start_time = time.time()
        self.fps = fps  # FPS 저장
        
        # 프레임 쓰기 스레드 시작
        self.writer_running = True
        self.writer_thread = threading.Thread(target=self._frame_writer_loop, daemon=True)
        self.writer_thread.start()
        
        # 시작 로그
        self.add_event("session_start", {"timestamp": self.start_time, "videoId": self.video_id})
        print(f"🎥 [Full] 세션 녹화 시작 (videoId: {self.video_id}): {self.video_path}")


    def _frame_writer_loop(self):
        """별도 스레드에서 큐의 프레임을 FFmpeg로 쓰기 (블로킹 방지)"""
        while self.writer_running or not self.frame_queue.empty():
            try:
                frame = self.frame_queue.get(timeout=0.1)
                if frame is None:  # 종료 신호
                    break
                self.ffmpeg_process.stdin.write(frame.tobytes())
                self.ffmpeg_process.stdin.flush()
                self.frame_queue.task_done()
            except Exception:
                pass  # 타임아웃 또는 종료

    def write_frame(self, frame):
        if self.is_recording and self.ffmpeg_process is not None:
            try:
                # [수정] 프레임 크기를 FFmpeg 설정 크기와 강제로 맞춤
                if frame.shape[1] != self.width or frame.shape[0] != self.height:
                    frame = cv2.resize(frame, (self.width, self.height))
                
                # 큐에 넣기 (블로킹 없음)
                self.frame_queue.put_nowait(frame.copy())  # 프레임 복사 (안전)
                self.frame_count += 1
            except:
                # 큐 가득 차면 프레임 skip (실시간 유지)
                pass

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

    def stop_recording(self, auto_upload=True, video_id=None):
        if not self.is_recording:
            return None, None

        self.is_recording = False
        
        # video_id 매개변수로 전달받은 값 사용 (우선순위)
        effective_video_id = video_id if video_id is not None else self.video_id
        
        # 1. 프레임 쓰기 스레드 종료 (큐 비우기 대기)
        if self.writer_thread and self.writer_thread.is_alive():
            self.writer_running = False  # 종료 신호
            self.frame_queue.put(None)  # 종료 신호 명시
            self.writer_thread.join(timeout=5.0)  # 최대 5초 대기
        
        # 2. FFmpeg 종료
        if self.ffmpeg_process:
            try:
                self.ffmpeg_process.stdin.close()
                self.ffmpeg_process.wait(timeout=10.0)
            except:
                pass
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
        
        # ========== AI 차단 플래그 끄기 (손님 퇴장) ==========
        # Mismatch Clip Recorder는 AI 재개 불필요 (Full Recorder만 재개)
        if "_mismatch" not in self.session_id:
            # 손님이 매장에서 완전히 나갔으므로 AI 절도 감지 재개
            from app.services.session_manager import session_manager
            session_manager.set_payment_in_progress(self.session_id, False)
            print(f"✅ [AI 재개] 손님 퇴장으로 AI 절도 감지 재개: sessionId={self.session_id}")
        
        # S3 업로드 + 백엔드 API 호출 (비동기)
        if auto_upload and effective_video_id:
            # duration 계산 (초 단위)
            duration_s = int(time.time() - self.start_time)
            
            threading.Thread(
                target=upload_full_session_async,
                args=(self.video_path, json_path, self.session_id, effective_video_id, duration_s)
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
                
                # 새 이벤트 루프 생성 (스레드에서 실행될 수 있으므로)
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        # 이미 실행 중인 루프가 있으면 새로 생성
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        event_id = loop.run_until_complete(notify_theft_event(
                            video_id=state.current_video_id,
                            session_id=session_id,
                            camera_role=state.camera_role,
                            ai_score=ai_score
                        ))
                        loop.close()
                    else:
                        event_id = loop.run_until_complete(notify_theft_event(
                            video_id=state.current_video_id,
                            session_id=session_id,
                            camera_role=state.camera_role,
                            ai_score=ai_score
                        ))
                except RuntimeError:
                    # 루프가 없으면 새로 생성
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    event_id = loop.run_until_complete(notify_theft_event(
                        video_id=state.current_video_id,
                        session_id=session_id,
                        camera_role=state.camera_role,
                        ai_score=ai_score
                    ))
                    loop.close()
                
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
        
        # event_id 가져오기 (이미 생성됨)
        event_id = state.current_theft_event_id if state else None
        
        threading.Thread(
            target=self._save_task,
            args=(filepath, frames_snapshot, session_id, video_id, event_id)  # event_id 추가
        ).start()
        
        return filepath

    def _save_task(self, filepath, frames, session_id, video_id, event_id):
        if not frames:
            print(f"⚠️ [Clip] 프레임이 비어있어 저장 생략")
            return
        
        h, w = frames[0].shape[:2]
        
        # 너비와 높이를 짝수로 맞춤 (H.264/YUV420p 필수)
        if w % 2 != 0:
            w -= 1
        if h % 2 != 0:
            h -= 1
        
        # 해상도가 보정되었다면 모든 프레임을 리사이즈
        if frames[0].shape[:2] != (h, w):
            import cv2
            frames = [cv2.resize(f, (w, h)) for f in frames]
        
        # FFmpeg stderr 로그 파일 경로
        import tempfile
        stderr_log = tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix='.log')
        
        # FFmpeg subprocess로 H264 인코딩 (GPU 우선, CPU fallback)
        gpu_success = False
        
        try:
            # GPU 시도
            print(f"🎬 [Clip] GPU 인코딩 시도 중... ({len(frames)}프레임, {w}x{h})")
            process = subprocess.Popen([
                'ffmpeg', '-y',
                '-f', 'rawvideo',
                '-vcodec', 'rawvideo',
                '-s', f'{w}x{h}',
                '-pix_fmt', 'bgr24',
                '-r', str(self.fps),
                '-i', '-',
                '-an',
                '-vcodec', 'h264_nvenc',
                '-pix_fmt', 'yuv420p',
                filepath
            ], stdin=subprocess.PIPE, stderr=stderr_log, bufsize=10**7)
            
            # GPU 프로세스 시작 확인
            import time
            time.sleep(0.1)
            if process.poll() is not None:
                raise Exception("GPU encoding process failed to start")
            
            # 프레임 쓰기 (BrokenPipeError 방지)
            try:
                for i, f in enumerate(frames):
                    if process.poll() is not None:
                        raise BrokenPipeError(f"FFmpeg process died at frame {i}/{len(frames)}")
                    process.stdin.write(f.tobytes())
                process.stdin.close()
                process.wait(timeout=10)
                
                if process.returncode == 0:
                    gpu_success = True
                    print(f"✅ [Clip] GPU 인코딩 성공: {filepath}")
                else:
                    raise Exception(f"FFmpeg GPU exited with code {process.returncode}")
                    
            except (BrokenPipeError, IOError) as e:
                print(f"⚠️ [Clip] GPU 인코딩 중 파이프 에러: {e}")
                process.kill()
                raise
            
        except Exception as e:
            # GPU 실패 시 stderr 로그 출력
            stderr_log.seek(0)
            stderr_content = stderr_log.read()
            if stderr_content:
                print(f"❌ [Clip] GPU 인코딩 실패 원인:\n{stderr_content[:500]}")  # 처음 500자만
            else:
                print(f"⚠️ [Clip] GPU 인코딩 실패: {e}")
            
            # CPU fallback
            try:
                print(f"🔄 [Clip] CPU 인코딩으로 전환 중...")
                stderr_log.truncate(0)
                stderr_log.seek(0)
                
                process = subprocess.Popen([
                    'ffmpeg', '-y',
                    '-f', 'rawvideo',
                    '-vcodec', 'rawvideo',
                    '-s', f'{w}x{h}',
                    '-pix_fmt', 'bgr24',
                    '-r', str(self.fps),
                    '-i', '-',
                    '-an',
                    '-vcodec', 'libx264',
                    '-pix_fmt', 'yuv420p',
                    filepath
                ], stdin=subprocess.PIPE, stderr=stderr_log, bufsize=10**7)
                
                # 프레임 쓰기 (BrokenPipeError 방지)
                try:
                    for i, f in enumerate(frames):
                        if process.poll() is not None:
                            raise BrokenPipeError(f"FFmpeg process died at frame {i}/{len(frames)}")
                        process.stdin.write(f.tobytes())
                    process.stdin.close()
                    process.wait(timeout=10)
                    
                    if process.returncode == 0:
                        print(f"✅ [Clip] CPU 인코딩 성공: {filepath}")
                    else:
                        raise Exception(f"FFmpeg CPU exited with code {process.returncode}")
                        
                except (BrokenPipeError, IOError) as e:
                    print(f"❌ [Clip] CPU 인코딩 중 파이프 에러: {e}")
                    stderr_log.seek(0)
                    stderr_content = stderr_log.read()
                    if stderr_content:
                        print(f"❌ [Clip] FFmpeg stderr:\n{stderr_content[:500]}")
                    process.kill()
                    stderr_log.close()
                    import os
                    os.unlink(stderr_log.name)
                    return  # 완전 실패, S3 업로드 생략
                    
            except Exception as cpu_error:
                print(f"❌ [Clip] CPU 인코딩도 실패: {cpu_error}")
                stderr_log.close()
                import os
                os.unlink(stderr_log.name)
                return  # 완전 실패, S3 업로드 생략
        
        # 로그 파일 정리
        stderr_log.close()
        import os
        os.unlink(stderr_log.name)
        
        # event_id가 없으면 S3 업로드 생략
        if not event_id:
            print(f"⚠️ [Clip] event_id가 없어서 S3 업로드 생략")
            return
        
        # 썸네일 생성 + S3 업로드 + 백엔드 절도 이벤트 종료 API 호출 (비동기)
        threading.Thread(
            target=upload_clip_with_thumbnail_and_notify,
            args=(filepath, session_id, video_id, event_id)  # event_id 추가
        ).start()