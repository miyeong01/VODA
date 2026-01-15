# YOLO11 Pose

[Ultralytics YOLO11 Pose Estimation Tutorial | Real-Time Object Tracking and Human Pose Detection](https://www.youtube.com/watch?v=AAkfToU3nAc&t=52s)

### 이미지
![pose result](./pose_result.jpg)
```py
from ultralytics import YOLO

# YOLO11 포즈 모델 로드 
model = YOLO("yolo11n-pose.pt")

# 테스트 이미지로 포즈 추정 실행
results = model("https://ultralytics.com/images/bus.jpg")
```


### 영상
![pose result](./street.gif)
```py
from ultralytics import YOLO

# YOLO11 포즈 모델 로드
model = YOLO("yolo11n-pose.pt")

# 영상에서 포즈 추정 실행
results = model.track(source="street.mp4", show=True, save=True, stream=True)
```