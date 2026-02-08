import cv2
import os
import logging
import json
import threading
import time
import asyncio
import subprocess
from datetime import datetime
from collections import deque
from queue import Queue  # 명시적 임포트

from app.services.s3_service import upload_full_session_async, upload_clip_with_thumbnail_and_notify
from app.services.backend_api import notify_video_start, notify_theft_event
import shutil

logger = logging.getLogger(__name__)

# ==========================================
# FFmpeg 경로 자동 탐지 (apt, conda, PATH 순서)
# ==========================================
def find_ffmpeg_binary():
    """사용 가능한 FFmpeg 바이너리 경로 찾기"""
    candidates = [
        '/usr/bin/ffmpeg',      # apt 설치 경로
        '/usr/local/bin/ffmpeg', # 수동 설치 경로
        shutil.which('ffmpeg'),  # PATH에서 찾기
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            logger.info(f"✅ [FFmpeg] 바이너리 발견: {path}")
            return path

    # 최후의 수단: 그냥 'ffmpeg' 사용 (PATH에서 찾음)
    logger.warning("⚠️ [FFmpeg] 바이너리 경로를 찾지 못함, 'ffmpeg' 명령어 직접 사용")
    return 'ffmpeg'

FFMPEG_BIN = find_ffmpeg_binary()

def check_ffmpeg_codec(codec_name):
    try:
        result = subprocess.run(
            [FFMPEG_BIN, '-codecs'],
            capture_output=True,
            text=True,
            timeout=5
        )
        return codec_name in result.stdout
    except Exception as e:
        logger.warning(f"⚠️ [FFmpeg] 코덱 확인 실패: {e}")
        return False

def check_nvenc_actually_works():
    """NVENC가 실제로 작동하는지 테스트 (1초 테스트 영상 인코딩)"""
    import tempfile
    test_output = tempfile.mktemp(suffix='.mp4')
    try:
        result = subprocess.run([
            FFMPEG_BIN, '-y',
            '-f', 'lavfi',
            '-i', 'testsrc=duration=0.5:size=64x64:rate=10',
            '-vcodec', 'h264_nvenc',
            '-preset', 'p1',
            '-pix_fmt', 'yuv420p',
            test_output
        ], capture_output=True, text=True, timeout=10)

        if result.returncode == 0 and os.path.exists(test_output) and os.path.getsize(test_output) > 0:
            logger.info("✅ [FFmpeg] NVENC 실제 인코딩 테스트 성공")
            return True
        else:
            logger.warning(f"⚠️ [FFmpeg] NVENC 테스트 실패 - returncode: {result.returncode}")
            if result.stderr:
                logger.warning(f"⚠️ [FFmpeg] NVENC stderr: {result.stderr[:300]}")
            return False
    except Exception as e:
        logger.warning(f"⚠️ [FFmpeg] NVENC 테스트 중 예외: {e}")
        return False
    finally:
        if os.path.exists(test_output):
            os.remove(test_output)

# 코덱 컴파일 여부 확인
_NVENC_COMPILED = check_ffmpeg_codec('h264_nvenc')
_LIBX264_AVAILABLE = check_ffmpeg_codec('libx264')

# NVENC는 실제 작동 테스트까지 수행
_NVENC_AVAILABLE = _NVENC_COMPILED and check_nvenc_actually_works() if _NVENC_COMPILED else False

logger.info(f"🔍 [FFmpeg] 사용 바이너리: {FFMPEG_BIN}")
logger.info(f"🔍 [FFmpeg] h264_nvenc 사용 가능: {_NVENC_AVAILABLE}")
logger.info(f"🔍 [FFmpeg] libx264 사용 가능: {_LIBX264_AVAILABLE}")

class FullSessionRecorder:
    def __init__(self, session_id, save_root="result_recordings"):
        self.session_id = session_id
        self.save_dir = os.path.join(save_root, session_id)
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

        self.ffmpeg_process = None
        self.is_recording = False
        self.event_logs = []
        self.start_time = 0.0
        self.video_path = ""
        self.video_id = None
        self.frame_count = 0
        self.fps = 10.0

        self.frame_queue = Queue(maxsize=30)
        self.writer_thread = None
        self.writer_running = False

    def start_recording(self, width, height, fps=10.0, video_id=None, request_video_id=True):
        logger.info(f"🔵 [Full] start_recording 호출됨 - width={width}, height={height}, fps={fps}")
        if self.is_recording:
            logger.warning(f"⚠️ [Full] 이미 녹화 중이므로 무시됨")
            return

        self.video_id = video_id
        if request_video_id and not self.video_id:
            logger.warning(f"⚠️ [Full] videoId 누락. 로컬 녹화만 진행됨.")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.video_path = os.path.join(self.save_dir, f"{self.session_id}_full_{timestamp}.mp4")
        logger.info(f"🔵 [Full] 비디오 경로: {self.video_path}")

        # 해상도 짝수 보정
        width = int(width)
        height = int(height)
        if width % 2 != 0: width -= 1
        if height % 2 != 0: height -= 1
        self.width = width
        self.height = height

        # ---------------------------------------------------------
        # [전략] GPU 우선 시도 -> 실패 시 CPU(libx264/ultrafast) 강제
        # ---------------------------------------------------------
        gpu_success = False
        logger.info(f"🔵 [Full] NVENC 사용가능: {_NVENC_AVAILABLE}, libx264 사용가능: {_LIBX264_AVAILABLE}")

        # 1. GPU 시도 (NVENC)
        if _NVENC_AVAILABLE:
            try:
                self.ffmpeg_process = subprocess.Popen([
                    FFMPEG_BIN, '-y',
                    '-f', 'rawvideo',
                    '-vcodec', 'rawvideo',
                    '-s', f'{self.width}x{self.height}',
                    '-pix_fmt', 'bgr24',
                    '-r', str(fps),
                    '-i', '-',
                    '-an',
                    '-vcodec', 'h264_nvenc',
                    '-preset', 'p1',
                    '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', # [수정] GPU에도 추가 권장
                    self.video_path
                ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10**8)

                time.sleep(0.1)
                poll_result = self.ffmpeg_process.poll()
                logger.info(f"🔵 [Full] GPU FFmpeg poll 결과: {poll_result}")
                if poll_result is None:
                    gpu_success = True
                    logger.info(f"✅ [Full] GPU(NVENC) 녹화 시작")
                else:
                    logger.warning(f"⚠️ [Full] GPU FFmpeg가 즉시 종료됨 (exit code: {poll_result})")
            except Exception as e:
                logger.warning(f"⚠️ [Full] GPU 초기화 실패: {e}")

        # 2. CPU Fallback - GPU 실패 시 실행
        if not gpu_success:
            # 코덱 선택: libx264 > mpeg4
            if _LIBX264_AVAILABLE:
                codec = 'libx264'
                extra_opts = ['-preset', 'ultrafast', '-tune', 'zerolatency']
                logger.info("ℹ️ [Full] CPU(libx264) 모드로 녹화 시작")
            else:
                codec = 'mpeg4'
                extra_opts = ['-q:v', '5']  # mpeg4 품질 설정
                logger.warning("⚠️ [Full] libx264 없음 - mpeg4 모드로 녹화 (브라우저 호환성 저하)")

            ffmpeg_cmd = [
                FFMPEG_BIN, '-y',
                '-f', 'rawvideo',
                '-vcodec', 'rawvideo',
                '-s', f'{self.width}x{self.height}',
                '-pix_fmt', 'bgr24',
                '-r', str(fps),
                '-i', '-',
                '-an',
                '-vcodec', codec,
                *extra_opts,
                '-pix_fmt', 'yuv420p',
                '-movflags', '+faststart',
                self.video_path
            ]

            logger.info(f"🔧 [Full] FFmpeg 명령어: {' '.join(ffmpeg_cmd[:10])}...")

            try:
                self.ffmpeg_process = subprocess.Popen(
                    ffmpeg_cmd,
                    stdin=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,  # [FIX] PIPE → DEVNULL (버퍼 오버플로우로 인한 deadlock 방지)
                    bufsize=10**8
                )
            except FileNotFoundError as e:
                logger.error(f"❌ [Full] FFmpeg 바이너리를 찾을 수 없음: {FFMPEG_BIN}")
                logger.error(f"❌ [Full] 에러: {e}")
                self.ffmpeg_process = None
                return
            except Exception as e:
                logger.error(f"❌ [Full] FFmpeg 시작 실패: {e}")
                self.ffmpeg_process = None
                return

            time.sleep(0.2)
            if self.ffmpeg_process.poll() is not None:
                logger.error(f"❌ [Full] FFmpeg 즉시 종료됨 (exit code: {self.ffmpeg_process.returncode})")
                self.ffmpeg_process = None
                return

            logger.info(f"✅ [Full] FFmpeg 프로세스 시작 성공 (PID: {self.ffmpeg_process.pid})")

        self.is_recording = True
        self.start_time = time.time()
        self.fps = fps

        self.writer_running = True
        self.writer_thread = threading.Thread(target=self._frame_writer_loop, daemon=True)
        self.writer_thread.start()

        self.add_event("session_start", {"timestamp": self.start_time, "videoId": self.video_id})
        logger.info(f"🎥 [Full] 녹화 시작: {self.video_path}")

    def _frame_writer_loop(self):
        frames_written = 0
        errors = 0
        while self.writer_running or not self.frame_queue.empty():
            try:
                frame = self.frame_queue.get(timeout=0.1)
                if frame is None: break
                if self.ffmpeg_process and self.ffmpeg_process.stdin:
                    # FFmpeg 프로세스가 아직 살아있는지 확인
                    poll_result = self.ffmpeg_process.poll()
                    if poll_result is not None:
                        errors += 1
                        if errors == 1:
                            logger.error(f"❌ [Full] FFmpeg 프로세스가 종료됨 (exit code: {poll_result})")
                        continue

                    self.ffmpeg_process.stdin.write(frame.tobytes())
                    frames_written += 1
                    if frames_written % 100 == 0:  # 매 100프레임마다 로그
                        logger.info(f"🔵 [Full] 프레임 {frames_written}개 FFmpeg에 전송됨")
                else:
                    errors += 1
                    if errors == 1:
                        logger.error(f"❌ [Full] FFmpeg 프로세스 또는 stdin이 None입니다!")
                self.frame_queue.task_done()
            except BrokenPipeError as e:
                errors += 1
                if errors == 1:
                    logger.error(f"❌ [Full] BrokenPipe - FFmpeg 프로세스가 죽었습니다: {type(e).__name__}: {e}")
            except Exception as e:
                errors += 1
                # if errors <= 3:  # 처음 3개 에러만 로깅
                    # logger.error(f"❌ [Full] 프레임 쓰기 실패: {type(e).__name__}: {e}")
        logger.info(f"🔵 [Full] _frame_writer_loop 종료 - 총 {frames_written}개 프레임 전송, {errors}개 에러")

    def write_frame(self, frame):
        if self.is_recording and self.ffmpeg_process:
            try:
                if frame.shape[1] != self.width or frame.shape[0] != self.height:
                    frame = cv2.resize(frame, (self.width, self.height))
                self.frame_queue.put_nowait(frame.copy())
                self.frame_count += 1
                if self.frame_count == 1:
                    logger.info(f"🔵 [Full] 첫 번째 프레임 큐에 추가됨 (shape: {frame.shape})")
            except Exception as e:
                if self.frame_count < 5:
                    logger.error(f"❌ [Full] write_frame 실패: {e}")
        elif self.frame_count == 0 and not self.is_recording:
            pass  # 아직 녹화 시작 전
        elif self.frame_count == 0 and not self.ffmpeg_process:
            logger.warning(f"⚠️ [Full] write_frame 호출됐으나 ffmpeg_process가 None")

    def add_event(self, event_type, metadata=None):
        if not self.is_recording: return
        rel_time = self.frame_count / self.fps if self.fps > 0 else 0.0
        self.event_logs.append({
            "type": event_type,
            "relative_time": round(rel_time, 2),
            "absolute_time": time.time(),
            "details": metadata or {}
        })

    def stop_recording(self, auto_upload=True, video_id=None):
        logger.info(f"🔵 [Full] stop_recording 호출됨 - frame_count={self.frame_count}, is_recording={self.is_recording}")
        if not self.is_recording: return None, None
        self.is_recording = False
        effective_video_id = video_id if video_id is not None else self.video_id

        if self.writer_thread and self.writer_thread.is_alive():
            logger.info(f"🔵 [Full] writer_thread 종료 대기 중...")
            self.writer_running = False
            self.frame_queue.put(None)
            self.writer_thread.join(timeout=5.0)
            logger.info(f"🔵 [Full] writer_thread 종료됨")

        if self.ffmpeg_process:
            logger.info(f"🔵 [Full] FFmpeg 프로세스 종료 중... (PID: {self.ffmpeg_process.pid})")
            try:
                self.ffmpeg_process.stdin.close()
                exit_code = self.ffmpeg_process.wait(timeout=10.0)
                logger.info(f"🔵 [Full] FFmpeg 종료됨 (exit code: {exit_code})")
            except Exception as e:
                logger.error(f"❌ [Full] FFmpeg 종료 중 에러: {e}")
            self.ffmpeg_process = None
        else:
            logger.warning(f"⚠️ [Full] stop_recording 시점에 ffmpeg_process가 None!")

        self.add_event("session_end", {"timestamp": time.time()})

        json_path = self.video_path.replace(".mp4", ".json")
        duration = self.frame_count / self.fps if self.fps > 0 else 0.0

        # 파일 상태 확인
        if os.path.exists(self.video_path):
            file_size = os.path.getsize(self.video_path)
            logger.info(f"🔵 [Full] 비디오 파일 크기: {file_size} bytes ({file_size/1024/1024:.2f} MB)")
        else:
            logger.error(f"❌ [Full] 비디오 파일이 생성되지 않음: {self.video_path}")

        meta = {
            "session_id": self.session_id,
            "start_time": self.start_time,
            "duration": round(duration, 2),
            "events": self.event_logs
        }

        with open(json_path, "w", encoding='utf-8') as f:
            json.dump(meta, f, indent=4, ensure_ascii=False)

        logger.info(f"💾 [Full] 녹화 종료 (길이: {round(duration, 2)}s)")

        if "_mismatch" not in self.session_id:
            from app.services.session_manager import session_manager
            session_manager.set_payment_in_progress(self.session_id, False)

        if auto_upload and effective_video_id:
            duration_s = int(time.time() - self.start_time)
            threading.Thread(
                target=upload_full_session_async,
                args=(self.video_path, json_path, self.session_id, effective_video_id, duration_s)
            ).start()

        return self.video_path, json_path


class RealTimeClipRecorder:
    def __init__(self, buffer_seconds=10, fps=10, save_root="temp_clips"):
        self.maxlen = buffer_seconds * fps
        self.buffer = deque(maxlen=self.maxlen)
        self.fps = fps
        self.save_root = save_root
        if not os.path.exists(save_root): os.makedirs(save_root)
        self.last_alert_time = 0
        self.COOLDOWN = 120  # 2분

    def update_frame(self, frame):
        self.buffer.append(frame)

    def trigger_alert(self, session_id, video_id, event_type="theft", state=None):
        # [FIX] 쿨다운 체크 제거: inference_pipline.py에서 이미 120초 쿨다운 관리 중
        # 중복 체크로 인한 알림 누락/중복 방지
        now = time.time()

        # --- API 알림 로직 (기존 유지) ---
        if state and state.current_video_id:
            try:
                confidence = sum(state.inference_history)/len(state.inference_history) if hasattr(state, 'inference_history') and state.inference_history else 0.8
                ai_score = int(confidence * 100)

                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)

                if loop.is_running():
                     # 실행 중인 루프가 있으면 run_coroutine_threadsafe 등을 써야 하지만
                     # 여기서는 간단히 새 루프 생성이나 기존 로직 유지
                     pass
                else:
                    event_id = loop.run_until_complete(notify_theft_event(
                        video_id=state.current_video_id,
                        session_id=session_id,
                        camera_role=state.camera_role,
                        ai_score=ai_score
                    ))
                    if event_id: state.current_theft_event_id = event_id
            except Exception as e:
                logger.error(f"❌ [API] 알림 실패: {e}")

        ts = datetime.now().strftime("%H%M%S")
        filename = f"alert_{session_id}_{event_type}_{ts}.mp4"
        filepath = os.path.join(self.save_root, filename)
        frames_snapshot = list(self.buffer)
        event_id = state.current_theft_event_id if state else None

        threading.Thread(
            target=self._save_task,
            args=(filepath, frames_snapshot, session_id, video_id, event_id)
        ).start()
        return filepath

    def _save_task(self, filepath, frames, session_id, video_id, event_id):
        if not frames: return
        h, w = frames[0].shape[:2]
        if w % 2 != 0: w -= 1
        if h % 2 != 0: h -= 1

        # 해상도 보정
        if frames[0].shape[:2] != (h, w):
            frames = [cv2.resize(f, (w, h)) for f in frames]

        process = None

        # 1. GPU 시도
        if _NVENC_AVAILABLE:
            try:
                process = subprocess.Popen([
                    FFMPEG_BIN, '-y',
                    '-f', 'rawvideo', '-vcodec', 'rawvideo',
                    '-s', f'{w}x{h}', '-pix_fmt', 'bgr24',
                    '-r', str(self.fps), '-i', '-', '-an',
                    '-vcodec', 'h264_nvenc', '-preset', 'p1',
                    '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', # [수정] 추가
                    filepath
                ], stdin=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=10**7)

                time.sleep(0.2)
                if process.poll() is not None:
                    raise Exception("GPU process failed immediately")

                # communicate()로 안정적 쓰기
                all_frames = b''.join([f.tobytes() for f in frames])
                process.communicate(input=all_frames)
                logger.info(f"🚨 [Clip] GPU 저장 완료: {filepath}")

            except Exception:
                if process: process.kill()
                process = None # CPU로 이동

        # 2. CPU Fallback (GPU 실패 시)
        if process is None:
            try:
                # 코덱 선택: libx264 > mpeg4
                if _LIBX264_AVAILABLE:
                    codec = 'libx264'
                    extra_opts = ['-preset', 'ultrafast']
                else:
                    codec = 'mpeg4'
                    extra_opts = ['-q:v', '5']
                    logger.warning("⚠️ [Clip] libx264 없음 - mpeg4 사용")

                ffmpeg_cmd = [
                    FFMPEG_BIN, '-y',
                    '-f', 'rawvideo', '-vcodec', 'rawvideo',
                    '-s', f'{w}x{h}', '-pix_fmt', 'bgr24',
                    '-r', str(self.fps), '-i', '-', '-an',
                    '-vcodec', codec,
                    *extra_opts,
                    '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart',
                    filepath
                ]

                process = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10**7)  # [FIX] PIPE → DEVNULL

                # communicate()로 안정적 쓰기
                all_frames = b''.join([f.tobytes() for f in frames])
                process.communicate(input=all_frames)
                logger.info(f"🚨 [Clip] CPU(libx264) 저장 완료: {filepath}")

            except Exception as e:
                logger.error(f"❌ [Clip] 저장 실패: {e}")
                return

        if event_id:
            threading.Thread(
                target=upload_clip_with_thumbnail_and_notify,
                args=(filepath, session_id, video_id, event_id)
            ).start()