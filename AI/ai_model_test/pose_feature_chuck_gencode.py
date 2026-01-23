import numpy as np
import os

# 1. 파일 경로 설정 (본인의 경로에 맞게 수정)
# 예: data_path = "./processed_data"
data_path = "./processed_data_chunks" 

x_path = os.path.join(data_path, 'train_X_part2.npy')
y_path = os.path.join(data_path, 'train_y_part2.npy')

print(f"📂 파일 로딩 중... {data_path}")

if os.path.exists(x_path) and os.path.exists(y_path):
    # 2. 파일 로드
    X_data = np.load(x_path)
    y_data = np.load(y_path)

    # 3. 기본 정보 출력
    print("\n" + "="*30)
    print(" [데이터 정보 확인]")
    print("="*30)
    print(f"✅ X 데이터(입력) 형태: {X_data.shape}")
    print(f"✅ y 데이터(정답) 형태: {y_data.shape}")
    
    # 4. 데이터 내용 자세히 보기
    print("\n[1] 클래스별 데이터 개수")
    unique, counts = np.unique(y_data, return_counts=True)
    class_names = {0: '일반(Normal)', 1: '절도(Theft)', 2: '파손(Broken)'}
    
    for label, count in zip(unique, counts):
        print(f" - {class_names.get(label, label)}: {count}개")

    print("\n[2] 데이터 샘플 확인 (첫 번째 데이터)")
    print(f" - 첫 번째 샘플의 라벨: {y_data[0]} ({class_names.get(y_data[0], 'Unknown')})")
    print(f" - 첫 번째 샘플의 좌표 데이터 일부 (5프레임만):")
    # (30프레임 중 앞 5개, 좌표 34개 중 앞 4개만 출력)
    print(X_data[0][:5, :4]) 
    
    print("\n[3] 데이터 값 범위 확인 (정규화 여부)")
    print(f" - Min값: {np.min(X_data):.4f}")
    print(f" - Max값: {np.max(X_data):.4f}")
    if 0.0 <= np.min(X_data) and np.max(X_data) <= 1.0:
        print(" -> 👍 0~1 사이로 정규화가 잘 되어 있습니다.")
    else:
        print(" -> ⚠️ 0~1 범위를 벗어납니다. 정규화 코드를 확인하세요.")

else:
    print(f"❌ 파일을 찾을 수 없습니다. 경로를 확인해주세요: {data_path}")