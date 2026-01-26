import sys
import os

# 프로젝트 루트 경로 추가 (src 모듈을 찾기 위함)
ROOT_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT_PATH)


from src.services.detection_service import TheftDetectionService

# ==============================================================================
# [설정] 경로 지정
# ==============================================================================
YOLO_MODEL = os.path.join(ROOT_PATH, "models", "pretrained", "yolov8n.pt")
TSM_CONFIG = os.path.join(ROOT_PATH, "config", "tsm_resnet50_crop_video.py")
TSM_CHECKPOINT = os.path.join(ROOT_PATH, "models", "checkpoints", "best_acc_top1_epoch_19.pth")

# 테스트할 원본 영상 (크롭 안 된 것)
TARGET_VIDEO = r"C:\ssafy\git\S14P11E105\AI\ai_model_test\data\processed\crop_person_5sec\validation\theft\C_3_12_41_BU_SMC_10-14_11-45-31_CA_RGB_DF2_M2_clip0_76_91.mp4"

def main():
    # 1. 서비스 생성 (여기서 모델들이 로드됨)
    service = TheftDetectionService(YOLO_MODEL, TSM_CONFIG, TSM_CHECKPOINT)

    # 2. 영상 분석 요청
    print("\n" + "="*50)
    result = service.analyze_video(TARGET_VIDEO)
    print("="*50)

    # 3. 결과 출력
    if result['status'] == 'success':
        data = result['data']
        label = data['label']
        conf = data['confidence']
        
        print(f"📊 최종 판정: {label}")
        print(f"📈 확신도: {conf:.2f}")
        
        if label == 'Theft':
            print("🚨 [경고] 절도 의심 행동 감지!")
        else:
            print("✅ 정상 행동입니다.")
            
        print(f"상세 점수: {data['all_scores']}")
    else:
        print(f"❌ 분석 실패: {result['message']}")

if __name__ == "__main__":
    main()