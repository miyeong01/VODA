import cv2
import os
import shutil
import glob

# ==============================================================================
# [설정] 검수할 폴더 경로
# ==============================================================================
TARGET_FOLDER = "./temp5/dataset_clips/normal"  # 검수할 영상들이 있는 폴더
TRASH_FOLDER = "./temp5/dataset_clips/trash"    # 삭제된 파일이 임시로 이동할 폴더

# 폴더가 없으면 생성
if not os.path.exists(TRASH_FOLDER):
    os.makedirs(TRASH_FOLDER)

# ==============================================================================

def review_videos():
    # 1. 영상 리스트 로드
    video_files = glob.glob(os.path.join(TARGET_FOLDER, "*.mp4"))
    video_files.sort() # 순서대로 정렬

    total = len(video_files)
    if total == 0:
        print("❌ 검수할 영상이 없습니다.")
        return

    print(f"🎬 총 {total}개의 영상을 검수합니다.")
    print("------------------------------------------------------")
    print(" [Space] : 유지 (다음 영상)")
    print(" [  D  ] : 삭제 (휴지통으로 이동)")
    print(" [  B  ] : 뒤로 가기 (이전 영상 복구)")
    print(" [  Q  ] : 종료")
    print("------------------------------------------------------")

    idx = 0
    while idx < total:
        video_path = video_files[idx]
        filename = os.path.basename(video_path)
        
        # 이미 휴지통으로 옮겨진 파일인지 확인 (뒤로가기 시 필요)
        if not os.path.exists(video_path):
            # 혹시 휴지통에 있다면 다시 가져오기 로직은 복잡해지므로,
            # 여기서는 리스트에 존재하지만 파일이 없으면 스킵합니다.
            if os.path.exists(os.path.join(TRASH_FOLDER, filename)):
                 # 뒤로가기로 왔는데 파일이 휴지통에 있다면 복구
                 shutil.move(os.path.join(TRASH_FOLDER, filename), video_path)
            else:
                idx += 1
                continue

        cap = cv2.VideoCapture(video_path)
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps <= 0: fps = 30 # FPS 정보를 못 읽으면 기본 30으로 설정
        wait_ms = int(100 / fps)

        action = None # 사용자의 결정

        while True:
            ret, frame = cap.read()
            
            # 영상이 끝나면 다시 처음으로 (Loop)
            if not ret:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue

            # 정보 표시 (Overlay)
            cv2.putText(frame, f"[{idx+1}/{total}] {filename}", (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, "Space: Keep | D: Delete | B: Back", (10, 60), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            cv2.imshow("Video Reviewer", frame)

            # waitKey에 계산된 딜레이 시간을 넣음
            key = cv2.waitKey(wait_ms) & 0xFF

            if key == ord(' '):  # Space: 유지
                action = 'keep'
                break
            elif key == ord('d'): # D: 삭제
                action = 'delete'
                break
            elif key == ord('b'): # B: 뒤로가기
                action = 'back'
                break
            elif key == ord('q'): # Q: 종료
                action = 'quit'
                break

        cap.release()

        # 결정에 따른 처리
        if action == 'quit':
            break
        
        elif action == 'delete':
            print(f"🗑️ 삭제됨: {filename}")
            try:
                shutil.move(video_path, os.path.join(TRASH_FOLDER, filename))
            except Exception as e:
                print(f"이동 실패: {e}")
            idx += 1
            
        elif action == 'keep':
            print(f"✅ 유지함: {filename}")
            idx += 1
            
        elif action == 'back':
            if idx > 0:
                print("⬅️ 이전 영상으로 이동")
                idx -= 1
            else:
                print("🚫 첫 번째 영상입니다.")

    cv2.destroyAllWindows()
    print("✨ 검수가 종료되었습니다.")

if __name__ == "__main__":
    review_videos()