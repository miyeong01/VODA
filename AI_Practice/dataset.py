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



with FaceLandmarker.create_from_options(options) as landmarker:
    # image_path = r"C:/ssafy/git/vscode/facedetect/fer-2013/test/angry/PrivateTest_1221822.jpg"
    # image_path = r"C:/Users/SSAFY/Downloads/face.jpg"
    image_path = r"C:/ssafy/git/vscode/facedetect/CKdataset/anger/S011_004_00000020.png"
    
    
    # 이미지 전처리
    mp_ready_image = preprocess_for_mediapipe(image_path)

    # 이미지 전처리 확인
    # verify_preprocessing(image_path, mp_ready_image)

    print(mp_ready_image)

    # 얼굴 표정 수치 추출
    detection_result = landmarker.detect(mp_ready_image)

    if detection_result.face_blendshapes:
        # 52개의 blendshape 결과 리스트
        blendshapes = detection_result.face_blendshapes[0]

        print(f"--- '{image_path}'의 표정 수치 추출 성공 ---")
        for idx, scene in enumerate(blendshapes):
            print(f"{scene.category_name}: {scene.score:.4f}")
            
        # AI 모델 학습용 데이터(숫자만 있는 리스트) 만들기
        scores_only = [scene.score for scene in blendshapes]
        print("\n추출된 52개 숫자 리스트:", scores_only)
    else:
        print("얼굴을 인식하지 못했습니다.")