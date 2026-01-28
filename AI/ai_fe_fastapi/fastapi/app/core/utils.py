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