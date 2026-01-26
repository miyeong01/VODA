import os
import sys
import glob
from tqdm import tqdm
import argparse

# src 모듈 경로 추가
current_dir = os.path.dirname(os.path.abspath(__file__))  # scripts 폴더
project_root = os.path.dirname(current_dir)               # CCTVAI 폴더 (루트)
sys.path.append(project_root)

from src.data.clip_generator import ClipGenerator

# ==============================================================================
# [기본 설정] (Argparse로 덮어쓰기 가능)
# ==============================================================================
DEFAULT_VIDEO_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test\video" # 본인 경로로 수정
DEFAULT_XML_ROOT = r"G:\내 드라이브\SSAFY_PJT_VODA\dataset\238-2.실내(편의점, 매장) 사람 이상행동 데이터\01-1.정식개방데이터\Test\xml"     # 본인 경로로 수정
OUTPUT_MODE = "croped"
DEFAULT_OUTPUT_ROOT = os.path.join(project_root, OUTPUT_MODE)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video_root", default=DEFAULT_VIDEO_ROOT)
    parser.add_argument("--xml_root", default=DEFAULT_XML_ROOT)
    parser.add_argument("--output_root", default=DEFAULT_OUTPUT_ROOT)
    parser.add_argument("--mode", choices=["normal", "theft", "both"], default="normal", help="추출 모드 선택")
    args = parser.parse_args()

    # 생성기 초기화
    generator = ClipGenerator(clip_duration=5, stride=5, max_clips=3)

    # XML 파일 리스트업
    xml_files = glob.glob(os.path.join(args.xml_root, "*.xml"))
    print(f"📂 작업 모드: {args.mode}")
    print(f"📄 파일 개수: {len(xml_files)}개")

    total_count = 0

    for xml_path in tqdm(xml_files, desc="Generating Clips"):
        # 영상 파일 찾기 (확장자 매칭)
        filename = os.path.splitext(os.path.basename(xml_path))[0]
        video_path = None
        for ext in [".mp4", ".avi", ".MP4"]:
            candidate = os.path.join(args.video_root, filename + ext)
            if os.path.exists(candidate):
                video_path = candidate
                break
        
        if not video_path: continue

        # 모드에 따라 실행
        if args.mode in ["normal", "both"]:
            total_count += generator.process_video(video_path, xml_path, args.output_root, mode="normal")
        
        if args.mode in ["theft", "both"]:
            total_count += generator.process_video(video_path, xml_path, args.output_root, mode="theft")

    print(f"✅ 완료! 총 {total_count}개의 클립이 생성되었습니다.")

if __name__ == "__main__":
    main()