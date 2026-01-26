import torch
import mmengine
from mmengine.logging.history_buffer import HistoryBuffer 
from mmaction.apis import init_recognizer, inference_recognizer
import os

torch.serialization.add_safe_globals([HistoryBuffer])

# ==============================================================================
# [설정] 경로를 본인 환경에 맞게 수정하세요!
# ==============================================================================
# 1. 설정 파일 (학습 때 썼던 그 파일)
CONFIG_FILE = r"C:\ssafy\git\vscode\cctvai\temp5\mmaction2\custom_tsm_config.py"

# 2. 학습된 모델 가중치 파일 (.pth)
# 학습 결과 폴더(work_dirs/tsm_theft_detection) 안에 있는 best_... 또는 epoch_50.pth 파일을 지정하세요.
CHECKPOINT_FILE = r"C:\ssafy\git\vscode\cctvai\temp5\AI_models\best_acc_top1_epoch_19.pth"
# (만약 best 파일이 없다면 epoch_50.pth 같은 가장 마지막 파일을 쓰세요)

# 3. 테스트할 1분짜리 영상 경로
# VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\dataset_clips\validation\theft\C_3_12_40_BU_SMC_10-14_11-43-44_CE_RGB_DF2_M2_clip0_76_91.mp4"
# VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset\validation\normal\C_3_12_40_BU_SMC_10-14_11-43-44_CD_RGB_DF2_M2_normal_15_30.mp4"
# VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset_croppedPerson\validation\theft\C_3_12_40_BU_SMC_10-14_11-43-44_CD_RGB_DF2_M2_clip0_79_94.mp4"
# VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset_croppedPerson\validation\theft\C_3_12_40_BU_SMC_10-14_11-43-44_CE_RGB_DF2_M2_clip0_76_91.mp4"
# VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset_croppedPerson\validation\normal\C_3_12_40_BU_SMC_10-14_11-43-44_CD_RGB_DF2_M2_normal_15_30.mp4"
# VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset_croppedPerson\validation\normal\C_3_12_40_BU_SMC_10-14_11-43-44_CD_RGB_DF2_M2_normal_30_45.mp4"
# VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset_croppedPerson\validation\theft\C_3_12_41_BU_DYA_07-29_15-20-29_CD_RGB_DF2_F2_clip0_71_86.mp4"
# VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset_croppedPerson\validation\theft\C_3_12_41_BU_DYA_07-29_15-20-29_CE_RGB_DF2_F2_clip0_68_83.mp4"
# VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset_croppedPerson\validation\theft\C_3_12_41_BU_DYA_07-29_15-20-29_CF_RGB_DF2_F2_clip0_69_84.mp4"
# VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset_croppedPerson\validation\normal\C_3_12_40_BU_SMC_10-14_11-43-44_CE_RGB_DF2_M2_normal_60_75.mp4"
# VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset_croppedPerson\validation\normal\C_3_12_41_BU_DYA_07-29_15-20-29_CD_RGB_DF2_F2_normal_15_30.mp4"
VIDEO_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset_croppedPerson\validation\normal\C_3_12_40_BU_SMC_10-14_11-43-44_CE_RGB_DF2_M2_normal_0_15.mp4"


# 4. 클래스 이름 (학습할 때 0번이 normal, 1번이 theft였음)
CLASSES = ['Normal (정상)', 'Theft (절도)']

# 5. 장치 설정 ('cuda:0'은 GPU, 없으면 'cpu')
DEVICE = 'cuda:0' if torch.cuda.is_available() else 'cpu'
# ==============================================================================

def main():
    print(f"🚀 모델을 불러오는 중... ({DEVICE})")
    
    # 1. 모델 초기화
    try:
        model = init_recognizer(CONFIG_FILE, CHECKPOINT_FILE, device=DEVICE)
    except Exception as e:
        print(f"❌ 모델 로딩 실패! 경로를 확인하세요.\n에러: {e}")
        return

    print(f"🎬 영상 분석 시작: {VIDEO_PATH}")
    
    if not os.path.exists(VIDEO_PATH):
        print("❌ 영상 파일이 없습니다. 경로를 확인해주세요.")
        return

    # 2. 추론 수행 (Inference)
    # MMAction2가 알아서 영상을 자르고 분석합니다.
    result = inference_recognizer(model, VIDEO_PATH)

    # 3. 결과 해석 (MMAction2 v1.x 기준)
    # result는 ActionDataSample 객체입니다.
    pred_scores = result.pred_score  # 각 클래스별 점수 (Tensor)
    
    # 점수 리스트로 변환
    scores = pred_scores.tolist()
    
    # 가장 높은 점수를 가진 클래스 찾기
    max_score = max(scores)
    max_index = scores.index(max_score)
    result_label = CLASSES[max_index]

    # 4. 결과 출력
    print("-" * 40)
    print(f"📊 분석 결과")
    print("-" * 40)
    print(f"👉 판정: {result_label}")
    print(f"📈 확신도(Confidence): {max_score:.2f}")
    print("-" * 40)
    
    # 상세 점수 출력
    print("[상세 점수]")
    for i, class_name in enumerate(CLASSES):
        print(f" - {class_name}: {scores[i]:.4f}")

    if result_label == 'Theft (절도)':
        print("\n🚨 경고: 절도 의심 행동이 감지되었습니다!")
    else:
        print("\n✅ 정상적인 상황입니다.")

if __name__ == "__main__":
    main() 