import torch
import mmengine
from mmengine.logging.history_buffer import HistoryBuffer 
from mmaction.apis import init_recognizer, inference_recognizer
import os

# 경고 무시용 (필수는 아님)
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

torch.serialization.add_safe_globals([HistoryBuffer])

# ==============================================================================
# [설정]
# ==============================================================================
CONFIG_FILE = r"C:\ssafy\git\vscode\cctvai\temp5\mmaction2\custom_tsm_config.py"
CHECKPOINT_FILE = r"C:\ssafy\git\vscode\cctvai\temp5\AI_models\best_acc_top1_epoch_19.pth"
ROOT_PATH = r"C:\ssafy\git\vscode\cctvai\temp5\test_dataset_croppedPerson\validation\theft"

CLASSES = ['Normal (정상)', 'Theft (절도)']
DEVICE = 'cuda:0' if torch.cuda.is_available() else 'cpu'
# ==============================================================================

def analyze_video(model, video_path):
    """
    영상 하나를 받아서 추론하고 결과를 출력하는 함수
    """
    print(f"\n🎬 영상 분석 중: {os.path.basename(video_path)}")
    
    try:
        # 추론 수행
        result = inference_recognizer(model, video_path)
        
        # 결과 해석
        pred_scores = result.pred_score
        scores = pred_scores.tolist()
        
        max_score = max(scores)
        max_index = scores.index(max_score)
        result_label = CLASSES[max_index]

        # 결과 출력
        print("-" * 30)
        print(f"👉 판정: {result_label}")
        print(f"📈 확신도: {max_score:.2f}")
        
        # 상세 점수 (옵션)
        # for i, class_name in enumerate(CLASSES):
        #     print(f"   - {class_name}: {scores[i]:.4f}")

        if result_label == 'Theft (절도)':
            print("🚨 [경고] 절도 의심!")
        else:
            print("✅ [정상]")
            
    except Exception as e:
        print(f"❌ 분석 실패: {e}")

def main():
    print(f"🚀 모델을 초기화 중입니다... ({DEVICE})")
    
    # 1. 모델 로딩은 루프 밖에서 '딱 한 번만' 수행
    try:
        model = init_recognizer(CONFIG_FILE, CHECKPOINT_FILE, device=DEVICE)
    except Exception as e:
        print(f"❌ 모델 로딩 실패! 경로를 확인하세요.\n에러: {e}")
        return

    print("✅ 모델 로딩 완료! 폴더 탐색을 시작합니다.\n")
    print(f"📂 대상 폴더: {ROOT_PATH}")

    # 2. 폴더 하위의 모든 파일 탐색
    count = 0
    for root, dirs, files in os.walk(ROOT_PATH):
        for file in files:
            # .mp4 파일만 골라냄 (대소문자 구분 없이)
            if file.lower().endswith('.mp4'):
                full_path = os.path.join(root, file)
                
                # 분석 함수 호출 (모델과 경로를 넘겨줌)
                analyze_video(model, full_path)
                count += 1

    print("\n" + "="*40)
    print(f"🏁 모든 작업 완료. 총 {count}개의 영상을 분석했습니다.")
    print("="*40)

if __name__ == "__main__":
    main()