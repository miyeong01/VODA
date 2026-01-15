import os
import csv
import tqdm # 진행률 표시를 위해 권장 (pip install tqdm)
import mediapipe as mp
import cv2
import numpy as np
import matplotlib.pyplot as plt

# meidapipe 설정
BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

# face landmarker 옵션 설정
options = FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='face_landmarker.task'),
    running_mode=VisionRunningMode.IMAGE,
    output_face_blendshapes=True,  # 필수!
    num_faces=1
)


def preprocess_for_mediapipe(image_path, target_size=(240, 240)):
    """
    48x48 흑백 이미지를 읽어서 MediaPipe가 인식 가능한 
    target_size의 RGB 이미지로 변환하는 함수
    """
    # 1. 이미지 로드 (cv2.IMREAD_COLOR를 사용하면 흑백도 3채널로 읽힘)
    bgr_image = cv2.imread(image_path, cv2.IMREAD_COLOR)
    
    if bgr_image is None:
        return None

    # 2. 이미지 크기 변환 (48x48 -> 240x240 추천)
    # MediaPipe FaceDetector가 192x192를 사용하므로, 그보다 조금 더 큰 240 이상을 추천합니다.
    resized_image = cv2.resize(bgr_image, target_size, interpolation=cv2.INTER_CUBIC)

    # 3. BGR을 RGB로 변환 (MediaPipe 필수 사항)
    rgb_image = cv2.cvtColor(resized_image, cv2.COLOR_BGR2RGB)

    # 4. MediaPipe 이미지 객체로 변환
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)
    
    return mp_image

def verify_preprocessing(image_path, image_preprocess):
    """
    원본 이미지와 전처리된 이미지를 확인하는 함수
    
    :param image_path: Description
    :param image_preprocess: Description
    """
    original_bgr = cv2.imread(image_path)

    # 3. 시각화 (Matplotlib 사용)
    plt.figure(figsize=(12, 5))
    
    # 왼쪽: 원본
    plt.subplot(1, 2, 1)
    plt.imshow(cv2.cvtColor(original_bgr, cv2.COLOR_BGR2RGB))
    plt.title(f"Original ({original_bgr.shape[1]}x{original_bgr.shape[0]})")
    plt.axis('off')
    
    # 오른쪽: 전처리된 이미지
    plt.subplot(1, 2, 2)
    plt.imshow(cv2.cvtColor(image_preprocess.numpy_view(), cv2.COLOR_BGR2RGB))
    plt.title(f"Preprocessed ({image_preprocess.width}x{image_preprocess.height})")
    plt.axis('off')
    
    plt.tight_layout()
    plt.show()


# 감정 레이블 정의 (폴더명과 일치해야 함)
folders = ['test', 'train']
# emotions = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
emotions = ['angry', 'happy', 'sad', 'neutral']
base_path = r"C:/ssafy/git/vscode/facedetect/CKdataset" # 학습 데이터 경로

# CSV 파일 생성
output_file = "fer2013_blendshapes_CKdataset.csv"

with open(output_file, mode='w', newline='') as f:
    writer = csv.writer(f)
    
    # 헤더 작성 (52개 수치 이름 + label)
    # 첫 번째 이미지에서 이름들을 가져오거나 직접 작성
    header = [f"score_{i}" for i in range(52)] + ["label"]
    writer.writerow(header)

    with FaceLandmarker.create_from_options(options) as landmarker:
        # for folder in folders:
        for emotion in emotions:
            folder_path = os.path.join(base_path, emotion)
            print(f"Processing {emotion}...")
            
            for filename in tqdm.tqdm(os.listdir(folder_path)):
                img_path = os.path.join(folder_path, filename)
                
                # 이전에 만든 전처리 함수 사용
                mp_image = preprocess_for_mediapipe(img_path)
                if mp_image is None: continue
                
                result = landmarker.detect(mp_image)
                
                if result.face_blendshapes:
                    # 52개의 점수 리스트 추출
                    scores = [s.score for s in result.face_blendshapes[0]]
                    # 점수 + 레이블(감정 이름) 저장
                    writer.writerow(scores + [emotion])

print(f"데이터셋 생성 완료: {output_file}")