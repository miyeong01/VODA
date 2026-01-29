# ====================================================
# [Helper] 유틸리티 함수
# ====================================================
import base64
import logging
import cv2
import numpy as np


logger = logging.getLogger(__name__)

def base64_to_cv2(base64_string: str) -> np.ndarray:
    """Base64 문자열을 OpenCV 이미지로 변환"""
    try:
        if "," in base64_string:
            base64_string = base64_string.split(",")[1]
        image_bytes = base64.b64decode(base64_string)
        np_array = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)
        return image
    except Exception as e:
        logger.error(f"이미지 디코딩 실패: {e}")
        return None


def create_thumbnail_from_video(video_path: str, output_path: str, frame_index: int = 0) -> bool:
    """
    영상에서 특정 프레임을 추출하여 썸네일(JPG)로 저장
    
    Args:
        video_path: 영상 파일 경로
        output_path: 썸네일 저장 경로
        frame_index: 추출할 프레임 인덱스 (0: 첫 프레임)
    
    Returns:
        성공 여부
    """
    try:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            logger.error(f"영상 파일 열기 실패: {video_path}")
            return False
        
        # 특정 프레임으로 이동
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            cv2.imwrite(output_path, frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
            logger.info(f"썸네일 생성 완료: {output_path}")
            return True
        else:
            logger.error(f"프레임 읽기 실패 (frame_index: {frame_index})")
            return False
    except Exception as e:
        logger.error(f"썸네일 생성 실패: {e}")
        return False
