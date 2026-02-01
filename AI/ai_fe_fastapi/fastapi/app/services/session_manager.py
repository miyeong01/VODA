# ====================================================
# [Class] 세션별 상태 관리 (SessionAIState)
# ====================================================
import os
from typing import Optional
from collections import deque
from app.services.recording_service import FullSessionRecorder, RealTimeClipRecorder

# 1. 개별 세션 상태 클래스 (기존과 동일)
class SessionAIState:
    def __init__(self, session_id: str):
        self.session_id = session_id
        
        # AI 분석용 버퍼
        self.frame_buffer = deque(maxlen=50)
        self.bbox_buffer = deque(maxlen=50)
        self.inference_history = deque(maxlen=10)
        
        # 상태 변수
        self.frame_cnt = 0
        self.person_patience = 0
        self.MAX_PATIENCE = 30 
        self.is_person_detected = False
        self.SINGLE_FRAME_THRESHOLD = 0.85  # 단일 프레임 AI 신뢰도 임계값
        self.THEFT_THRESHOLD = 0.6          # 10개 프레임 투표 임계값
        self.current_status = "Initializing"
        self.is_theft = False
        
        # [NEW] 오탐율 감소: 쿨다운 기능
        self.last_alert_time = 0  # 마지막 도난 알림 시각 (초)
        
        # ==========================================
        # [NEW] Backend API 응답 캐싱
        # ==========================================
        self.current_video_id: Optional[int] = None  # /ai/videos/start에서 받은 videoId
        self.current_theft_event_id: Optional[int] = None  # /ai/events/theft에서 받은 eventId
        self.camera_role: str = "MAIN_HALL"  # 카메라 역할 (기본값)
        
        # FPS 측정용 (실시간 계산)
        self.last_frame_time = None  # 마지막 프레임 수신 시각
        self.fps_samples = deque(maxlen=30)  # 최근 30개 프레임 기준 FPS 계산
        
        # ==========================================
        # [녹화 시스템] Dual Recorder 초기화
        # ==========================================
        # 1. 아카이빙용 (입장~퇴장 풀녹화)
        self.full_recorder = FullSessionRecorder(session_id)
        
        # 2. 알림용 (최근 10초 버퍼링)
        self.clip_recorder = RealTimeClipRecorder(buffer_seconds=10)
        
        # 3. 미결제 클립 레코더 (KIOSK + MAIN_HALL)
        self.kiosk_clip_recorders = {
            "MAIN_HALL": None,  # FullSessionRecorder 인스턴스
            "KIOSK": None       # FullSessionRecorder 인스턴스
        }
        
        # 4. KIOSK 상품 분석용 최신 프레임 (단일 프레임만 유지)
        self.latest_kiosk_frame = None  # OpenCV 이미지 (BGR)
        
        # ==========================================
        # [NEW] 결제 프로세스 진행 중 플래그
        # ==========================================
        self.is_payment_in_progress = False  # 결제 중에는 절도 감지 OFF

# 2. 전체 세션 관리자 (Manager)
class SessionManager:
    def __init__(self):
        # Key: "{client_id}_{camera_role}" (str), Value: SessionAIState
        self._active_sessions: dict[str, SessionAIState] = {}
        # Key: sessionId (str), Value: client_id (int) - HTTP에서 state 조회용
        self._session_id_map: dict[str, int] = {}

    def add_session(self, client_id: int, camera_role: str = "MAIN_HALL") -> SessionAIState:
        """새로운 세션을 생성하고 저장소에 등록"""
        # 카메라별 복합 키 생성
        session_key = f"{client_id}_{camera_role}"
        
        # 이미 존재하면 반환
        if session_key in self._active_sessions:
            return self._active_sessions[session_key]
        
        # browser_service에서 실제 sessionId 가져오기
        from app.services.browser_service import get_current_session_id
        
        session_id = get_current_session_id()
        
        state = SessionAIState(session_id=session_id)
        state.camera_role = camera_role  # 카메라 역할 설정
        self._active_sessions[session_key] = state
        self._session_id_map[session_id] = client_id  # sessionId 매핑 저장
        
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"[SessionManager] 새 세션 생성: camera={camera_role}, sessionId={session_id[:8]}...")
        return state

    def remove_session(self, client_id: int, camera_role: str = None):
        """세션 종료 및 정리"""
        if camera_role:
            # 특정 카메라만 제거
            session_key = f"{client_id}_{camera_role}"
            if session_key in self._active_sessions:
                del self._active_sessions[session_key]
        else:
            # 해당 client_id의 모든 카메라 세션 제거
            keys_to_remove = [k for k in self._active_sessions.keys() if k.startswith(f"{client_id}_")]
            for key in keys_to_remove:
                del self._active_sessions[key]

    def get_session(self, client_id: int, camera_role: str = "MAIN_HALL") -> SessionAIState:
        """특정 클라이언트의 상태 조회"""
        session_key = f"{client_id}_{camera_role}"
        return self._active_sessions.get(session_key)
    
    def get_session_by_id(self, session_id: str) -> Optional[SessionAIState]:
        """sessionId로 세션 조회 (카메라 역할 무관)"""
        client_id = self._session_id_map.get(session_id)
        if not client_id:
            return None
        
        # 임의로 MAIN_HALL 역할 키로 조회 (둘 다 같은 sessionId를 공유)
        session_key = f"{client_id}_MAIN_HALL"
        return self._active_sessions.get(session_key)
    
    def set_payment_in_progress(self, session_id: str, value: bool):
        """
        sessionId에 해당하는 모든 카메라 세션(KIOSK, MAIN_HALL)의
        is_payment_in_progress 플래그를 설정
        """
        client_id = self._session_id_map.get(session_id)
        if not client_id:
            print(f"⚠️ [SessionManager] sessionId를 찾을 수 없음: {session_id}")
            return
        
        # KIOSK, MAIN_HALL 모든 세션에 플래그 설정
        for camera_role in ["KIOSK", "MAIN_HALL"]:
            session_key = f"{client_id}_{camera_role}"
            state = self._active_sessions.get(session_key)
            if state:
                state.is_payment_in_progress = value
                print(f"✅ [SessionManager] is_payment_in_progress={value} 설정: {session_key}")
            else:
                print(f"⚠️ [SessionManager] 세션을 찾을 수 없음: {session_key}")

    def update_session_id(self, client_id: int, old_session_id: str, new_session_id: str):
        """sessionId 업데이트 (WebSocket 첫 프레임 수신 시)"""
        # 기존 매핑 제거
        if old_session_id in self._session_id_map:
            del self._session_id_map[old_session_id]
        
        # 새 매핑 추가
        self._session_id_map[new_session_id] = client_id

    def get_all_session_stats(self) -> list:
        """모니터링용: 모든 세션의 요약 정보 반환"""
        stats = []
        for session_key, state in self._active_sessions.items():
            stats.append({
                "session_key": session_key,
                "session_id": state.session_id,
                "camera_role": state.camera_role,
                "buffer_size": len(state.frame_buffer),
                "status": state.current_status,
                "is_theft": state.is_theft,
                "person_detected": state.is_person_detected
            })
        return stats

    def get_active_count(self) -> int:
        return len(self._active_sessions)

# 3. 싱글톤 인스턴스 생성
# (다른 파일에서는 이 변수를 import해서 사용)
session_manager = SessionManager()