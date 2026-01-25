import cv2
import os
import glob
from ultralytics import YOLO
from tqdm import tqdm

# ==============================================================================
# [설정 영역] 리눅스 환경에 맞춤
# ==============================================================================
INPUT_ROOT = "./temp5/test_dataset" 
OUTPUT_ROOT = "./temp5/test_dataset_croppedPerson"
MODEL_PATH = 'yolov8n.pt'
TARGET_SIZE = (256, 256)      # TSM 학습용
CONFIDENCE = 0.5
PADDING = 30
# ==============================================================================
def process_single_video(input_path, output_path, model):
    """ 영상 하나를 처리하여 저장하는 함수 """
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        return False

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps == 0: fps = 30.0
    
    # 리눅스/윈도우 호환성을 위해 mp4v 사용 (MMAction2 권장)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = None

    frame_count = 0
    saved_frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret: break
        frame_count += 1

        # 1. YOLO 추론 (사람만)
        results = model.predict(frame, classes=0, conf=CONFIDENCE, verbose=False)

        # 2. 사람 감지 확인
        if len(results[0].boxes) > 0:
            # 가장 신뢰도 높은 사람 선택
            box = results[0].boxes[0].xyxy.cpu().numpy()[0]
            x1, y1, x2, y2 = map(int, box)

            # Padding
            h, w, _ = frame.shape
            x1 = max(0, x1 - PADDING)
            y1 = max(0, y1 - PADDING)
            x2 = min(w, x2 + PADDING)
            y2 = min(h, y2 + PADDING)

            # Crop
            cropped_frame = frame[y1:y2, x1:x2]

            # Resize & Save
            if cropped_frame.size > 0:
                final_frame = cv2.resize(cropped_frame, TARGET_SIZE)

                if writer is None:
                    writer = cv2.VideoWriter(output_path, fourcc, fps, TARGET_SIZE)
                
                writer.write(final_frame)
                saved_frame_count += 1

    cap.release()
    if writer:
        writer.release()
    
    # 만약 저장된 프레임이 하나도 없다면(사람이 아예 안 찍힘) 파일 삭제 (학습 에러 방지)
    if saved_frame_count == 0 and os.path.exists(output_path):
        os.remove(output_path)
        return False

    return True

def main():
    # YOLO 모델 로드
    print(f"🚀 YOLO 모델 로딩 중... ({MODEL_PATH})")
    model = YOLO(MODEL_PATH)

    # 처리할 전체 파일 리스트업
    video_files = []
    for root, dirs, files in os.walk(INPUT_ROOT):
        for file in files:
            if file.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                video_files.append(os.path.join(root, file))

    print(f"📂 입력 루트: {INPUT_ROOT}")
    print(f"🎬 발견된 전체 영상: {len(video_files)}개")
    print("-" * 50)

    success_count = 0

    # 전체 파일 순회
    for input_path in tqdm(video_files, desc="Dataset Processing"):
        # 1. 상대 경로 계산 (예: train/normal/video01.mp4)
        relative_path = os.path.relpath(input_path, INPUT_ROOT)
        
        # 2. 출력 경로 생성 (예: .../test_dataset_cropped/train/normal/video01.mp4)
        output_path = os.path.join(OUTPUT_ROOT, relative_path)
        
        # 확장자 통일 (.mp4)
        file_name_no_ext = os.path.splitext(output_path)[0]
        output_path = file_name_no_ext + ".mp4"

        # 3. 해당 폴더가 없으면 생성 (구조 복사)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # 이미 처리된 파일 스킵
        if os.path.exists(output_path):
            continue

        # 4. 크롭 및 저장 수행
        if process_single_video(input_path, output_path, model):
            success_count += 1

    print("-" * 50)
    print(f"✅ 작업 완료!")
    print(f"📊 변환 성공: {success_count} / {len(video_files)}")
    print(f"📁 저장 폴더 구조 확인: tree {OUTPUT_ROOT}")

if __name__ == "__main__":
    main()