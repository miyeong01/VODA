import sys
import os

# 프로젝트 루트 경로 추가 (src 모듈을 찾기 위함)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.services.detection_service import TheftDetectionService

# ==============================================================================
# [설정] 경로 지정
# ==============================================================================
YOLO_MODEL = 'yolov8n.pt'
TSM_CONFIG = r"C:\ssafy\git\vscode\cctvai\temp5\mmaction2\custom_tsm_config.py"
TSM_CHECKPOINT = r"C:\ssafy\git\vscode\cctvai\temp5\AI_models\best_acc_top1_epoch_19.pth"

# 테스트할 원본 영상 (크롭 안 된 것)
TARGET_VIDEO = r"C:\ssafy\git\vscode\cctvai\temp5\test_video_sample.mp4" 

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
        label = data['final_label']
        conf = data['confidence']
        
        print(f"📊 최종 판정: {label}")
        print(f"📈 확신도: {conf:.2f}")
        
        if label == 'Theft':
            print("🚨 [경고] 절도 의심 행동 감지!")
        else:
            print("✅ 정상 행동입니다.")
            
        print(f"상세 점수: {data['details']}")
    else:
        print(f"❌ 분석 실패: {result['message']}")

if __name__ == "__main__":
    main()