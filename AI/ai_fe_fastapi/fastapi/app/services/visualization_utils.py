import cv2
import numpy as np
from typing import List
import logging

logger = logging.getLogger(__name__)


def display_yolo_detection(image: np.ndarray, bbox: List[int], 
                          window_name: str = "YOLO Detection") -> None:
    """
    YOLO 바운딩 박스를 화면에 실시간 표시
    
    Args:
        image: 원본 이미지 (numpy array)
        bbox: 바운딩 박스 좌표 [x1, y1, x2, y2]
        window_name: 윈도우 이름
    """
    try:
        img_copy = image.copy()
        x1, y1, x2, y2 = bbox
        
        # 바운딩 박스 그리기 (녹색)
        cv2.rectangle(img_copy, (x1, y1), (x2, y2), (0, 255, 0), 2)
        
        # 라벨 텍스트
        cv2.putText(img_copy, "Person", (x1, y1 - 10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # 화면에 표시
        cv2.imshow(window_name, img_copy)
        cv2.waitKey(1)  # 1ms 대기 (비동기 업데이트)
        
    except Exception as e:
        logger.error(f"❌ YOLO display failed: {e}")


def display_tsm_input_frames(frames: List[np.ndarray], 
                            window_name: str = "TSM Input Frames") -> None:
    """
    TSM 입력 프레임 그리드를 화면에 실시간 표시 (2x4)
    
    Args:
        frames: 8개의 프레임 리스트 (각 224x224)
        window_name: 윈도우 이름
    """
    try:
        if len(frames) != 8:
            logger.warning(f"Expected 8 frames, got {len(frames)}")
            return
        
        # 2x4 그리드 생성
        rows, cols = 2, 4
        h, w = frames[0].shape[:2]
        grid = np.zeros((h * rows, w * cols, 3), dtype=np.uint8)
        
        for idx, frame in enumerate(frames):
            row = idx // cols
            col = idx % cols
            frame_copy = frame.copy()
            
            # 프레임 인덱스 번호 표시
            cv2.putText(frame_copy, f"Frame {idx}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
            
            grid[row*h:(row+1)*h, col*w:(col+1)*w] = frame_copy
        
        # 화면에 표시
        cv2.imshow(window_name, grid)
        cv2.waitKey(1)  # 1ms 대기 (비동기 업데이트)
        
        logger.debug(f"✅ Displayed TSM input frames")
        
    except Exception as e:
        logger.error(f"❌ TSM display failed: {e}")


def close_all_windows() -> None:
    """모든 OpenCV 윈도우 닫기"""
    try:
        cv2.destroyAllWindows()
        logger.info("🔒 Closed all visualization windows")
    except Exception as e:
        logger.error(f"❌ Failed to close windows: {e}")
