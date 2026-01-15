import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from ultralytics import YOLO

# YOLO11 포즈 모델 로드
model = YOLO("yolo11n-pose.pt")

# 영상에서 포즈 추정 실행
results = model.track(source="street.mp4", show=True, save=True, stream=True)

for r in results:
    pass  # 프레임별 처리
