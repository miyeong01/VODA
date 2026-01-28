# ====================================================
# [Class] 세션별 상태 관리 (SessionAIState)
# ====================================================
import os
from collections import deque
from app.services.recording_service import SmartRecorderService

# 1. 개별 세션 상태 클래스 (기존과 동일)
class SessionAIState:
    def __init__(self, session_id: str):
        self.session_id = session_id
        
        # 버퍼 및 로직 변수들
        self.frame_buffer = deque(maxlen=8)
        self.bbox_buffer = deque(maxlen=8)
        self.inference_history = deque(maxlen=10)
        
        self.frame_cnt = 0
        self.person_patience = 0
        self.MAX_PATIENCE = 30 
        self.is_person_detected = False
        self.THEFT_THRESHOLD = 0.6
        self.current_status = "Initializing"
        self.is_theft = False
        
        # 녹화 서비스
        save_dir = os.path.join("result_recordings", session_id)
        self.recorder = SmartRecorderService(save_dir=save_dir)

# 2. 전체 세션 관리자 (Manager)
class SessionManager:
    def __init__(self):
        # Key: client_id (int), Value: SessionAIState
        self._active_sessions: dict[int, SessionAIState] = {}

    def add_session(self, client_id: int) -> SessionAIState:
        """새로운 세션을 생성하고 저장소에 등록"""
        # 초기 session_id는 임시로 부여, 이후 프레임 수신 시 업데이트 가능
        state = SessionAIState(session_id=f"temp_{client_id}")
        self._active_sessions[client_id] = state
        return state

    def remove_session(self, client_id: int):
        """세션 종료 및 정리"""
        if client_id in self._active_sessions:
            del self._active_sessions[client_id]

    def get_session(self, client_id: int) -> SessionAIState:
        """특정 클라이언트의 상태 조회"""
        return self._active_sessions.get(client_id)

    def get_all_session_stats(self) -> list:
        """모니터링용: 모든 세션의 요약 정보 반환"""
        stats = []
        for cid, state in self._active_sessions.items():
            stats.append({
                "client_id": cid,
                "session_id": state.session_id,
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