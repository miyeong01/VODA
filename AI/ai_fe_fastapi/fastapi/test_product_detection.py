"""
상품 인식 기능 테스트 스크립트

사용법:
1. 서버가 실행 중인지 확인
2. python test_product_detection.py 실행
"""
import requests
import json

# API 엔드포인트
BASE_URL = "http://localhost:8000"
ANALYZE_ENDPOINT = f"{BASE_URL}/kiosk/analyze"

def test_product_analysis():
    """상품 분석 API 테스트"""
    
    print("=" * 60)
    print("📦 상품 인식 API 테스트")
    print("=" * 60)
    
    # 테스트 요청 데이터
    test_data = {
        "sessionId": "4bc15125-619d-4d4b-a62a-b3e4fe4c5954",
        "cameraRoles": ["KIOSK"]
    }
    
    print(f"\n📤 요청 데이터:")
    print(json.dumps(test_data, indent=2, ensure_ascii=False))
    
    try:
        # API 호출
        print(f"\n🔄 API 호출 중: POST {ANALYZE_ENDPOINT}")
        response = requests.post(ANALYZE_ENDPOINT, json=test_data, timeout=10)
        
        print(f"\n📊 응답 상태: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ 응답 성공!")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            # 결과 분석
            items = result.get("items", [])
            print(f"\n📦 인식된 상품:")
            if items:
                for item in items:
                    print(f"  - {item['name']}: {item['count']}개")
            else:
                print("  ⚠️ 인식된 상품 없음 (프레임이 없거나 모델 미로드)")
        else:
            print(f"\n❌ 에러 발생:")
            print(response.text)
    
    except requests.exceptions.ConnectionError:
        print("\n❌ 서버에 연결할 수 없습니다.")
        print("💡 서버가 실행 중인지 확인하세요: uvicorn main:app --reload")
    
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
    
    print("\n" + "=" * 60)


def test_health_check():
    """헬스 체크 API 테스트"""
    
    print("\n🏥 헬스 체크 테스트")
    print("-" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 서버 상태:")
            print(f"  - 상태: {result.get('status')}")
            print(f"  - 활성 브라우저: {result.get('activeBrowsers')}")
            print(f"  - 활성 WebSocket: {result.get('activeWebsockets')}")
        else:
            print(f"❌ 헬스 체크 실패: {response.status_code}")
    
    except Exception as e:
        print(f"❌ 헬스 체크 에러: {e}")
    
    print("-" * 60)


if __name__ == "__main__":
    # 헬스 체크 먼저 수행
    test_health_check()
    
    # 상품 분석 테스트
    test_product_analysis()
    
    print("\n💡 참고사항:")
    print("  1. 상품 인식을 위해서는 KIOSK 카메라로 프레임이 전송되어야 합니다.")
    print("  2. 모델 파일이 없으면 빈 리스트가 반환됩니다.")
    print("  3. 모델 경로: config.py의 PRODUCT_DETECTION_MODEL_PATH 확인")
