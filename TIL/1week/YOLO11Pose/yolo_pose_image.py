from ultralytics import YOLO

# YOLO11 포즈 모델 로드 (자동으로 다운로드됨)
model = YOLO("yolo11n-pose.pt")

# 테스트 이미지로 포즈 추정 실행
results = model("https://ultralytics.com/images/bus.jpg")

'''
# 결과 출력
for result in results:
    # 바운딩 박스 정보
    if result.boxes is not None:
        print(f"감지된 객체 수: {len(result.boxes)}")

    # 키포인트 정보
    if result.keypoints is not None:
        keypoints = result.keypoints
        print(f"키포인트 shape: {keypoints.xy.shape}")
        print(f"키포인트 좌표 (첫 번째 사람):")
        if len(keypoints.xy) > 0:
            for i, kpt in enumerate(keypoints.xy[0]):
                print(f"  관절 {i}: x={kpt[0]:.1f}, y={kpt[1]:.1f}")
'''

# 결과 이미지 저장
results[0].save(filename="pose_result.jpg")


