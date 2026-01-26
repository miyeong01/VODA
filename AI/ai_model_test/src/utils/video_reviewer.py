# 전처리된 영상을 확인하고 삭제할 수 있는 class, 코드 사용 예시
"""
import sys
import os

# 프로젝트 루트 경로를 sys.path에 추가 (src 모듈을 불러오기 위함)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils.video_reviewer import VideoReviewer

# [설정] 경로 지정
# 예: data/processed/clips_theft 폴더를 검수하고 싶을 때
SOURCE_DIR = "./data/processed/clips_theft"
TRASH_DIR = "./data/processed/clips_trash"

def main():
    # 클래스 인스턴스 생성 및 실행
    reviewer = VideoReviewer(target_folder=SOURCE_DIR, trash_folder=TRASH_DIR)
    reviewer.run()

if __name__ == "__main__":
    main()
"""


import cv2
import os
import shutil
import glob

class VideoReviewer:
    def __init__(self, target_folder, trash_folder, file_ext="*.mp4"):
        """
        :param target_folder: 검수할 영상이 있는 폴더 경로
        :param trash_folder: 삭제된 파일이 이동할 휴지통 폴더 경로
        :param file_ext: 대상 파일 확장자 (기본: *.mp4)
        """
        self.target_folder = target_folder
        self.trash_folder = trash_folder
        self.file_ext = file_ext
        
        # 휴지통 폴더 생성
        os.makedirs(self.trash_folder, exist_ok=True)
        
        # 영상 리스트 로드 및 정렬
        self.video_files = glob.glob(os.path.join(self.target_folder, self.file_ext))
        self.video_files.sort()
        self.total = len(self.video_files)

    def _play_video_loop(self, video_path, idx, filename):
        """단일 영상을 재생하고 사용자 입력을 받는 내부 함수"""
        cap = cv2.VideoCapture(video_path)
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps <= 0: fps = 30
        wait_ms = int(1000 / fps) if fps > 0 else 33 # fps를 설정하는 부분, 높으면 빨라짐.

        action = None
        
        while True:
            ret, frame = cap.read()
            if not ret: # 영상 끝나면 반복
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue

            # UI 텍스트 오버레이
            cv2.putText(frame, f"[{idx+1}/{self.total}] {filename}", (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, "Space: Keep | D: Delete | B: Back | Q: Quit", (10, 60), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            cv2.imshow("Video Reviewer", frame)

            key = cv2.waitKey(wait_ms) & 0xFF
            
            if key == ord(' '): action = 'keep'; break
            elif key == ord('d'): action = 'delete'; break
            elif key == ord('b'): action = 'back'; break
            elif key == ord('q'): action = 'quit'; break
        
        cap.release()
        return action

    def _restore_file_if_in_trash(self, filename, video_path):
        """뒤로가기 시 파일이 휴지통에 있다면 복구"""
        trash_path = os.path.join(self.trash_folder, filename)
        if os.path.exists(trash_path):
            shutil.move(trash_path, video_path)
            print(f"♻️ 복구됨 (Back): {filename}")
            return True
        return False

    def run(self):
        """검수 실행 메인 함수"""
        if self.total == 0:
            print("❌ 검수할 영상이 없습니다.")
            return

        print(f"🎬 총 {self.total}개의 영상을 검수합니다.")
        
        idx = 0
        while idx < self.total:
            video_path = self.video_files[idx]
            filename = os.path.basename(video_path)

            # 파일이 없으면 휴지통 확인 (이전 영상으로 돌아왔을 때 대비)
            if not os.path.exists(video_path):
                if not self._restore_file_if_in_trash(filename, video_path):
                    print(f"⚠️ 파일을 찾을 수 없어 건너뜁니다: {filename}")
                    idx += 1
                    continue

            # 영상 재생 및 사용자 액션 대기
            action = self._play_video_loop(video_path, idx, filename)

            # 액션 처리
            if action == 'quit':
                break
            
            elif action == 'delete':
                dest_path = os.path.join(self.trash_folder, filename)
                try:
                    shutil.move(video_path, dest_path)
                    print(f"🗑️ 삭제됨: {filename}")
                except Exception as e:
                    print(f"❌ 이동 실패: {e}")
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