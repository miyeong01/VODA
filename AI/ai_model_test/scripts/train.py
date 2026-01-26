import argparse
import os
import sys
from mmengine.config import Config
from mmengine.runner import Runner

# 프로젝트 루트 경로를 sys.path에 추가 (혹시 src의 커스텀 모듈을 쓸 경우를 대비)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def parse_args():
    parser = argparse.ArgumentParser(description='Train a model using MMAction2')
    # 기본값으로 우리가 만든 config 파일 경로를 지정해둡니다.
    parser.add_argument('config', help='train config file path', 
                        default='configs/tsm_resnet50_crop_video.py', nargs='?')
    parser.add_argument('--work-dir', help='the dir to save logs and models')
    args = parser.parse_args()
    return args

def main():
    args = parse_args()

    # 1. Config 파일 불러오기
    cfg = Config.fromfile(args.config)

    # 2. Work Directory(결과 저장소) 설정
    # 커맨드라인에서 입력받은 값이 있으면 그걸 우선하고, 없으면 Config 파일 설정 따름
    if args.work_dir is not None:
        cfg.work_dir = args.work_dir
    elif cfg.get('work_dir', None) is None:
        # Config에도 없으면 기본값 설정
        cfg.work_dir = './models/checkpoints/default_exp'

    # 3. Runner 생성 (학습 엔진 초기화)
    # MMAction2는 Runner가 데이터 로드, 모델 빌드, 학습 루프를 모두 담당합니다.
    runner = Runner.from_cfg(cfg)

    # 4. 학습 시작!
    print(f"🚀 학습을 시작합니다. Config: {args.config}")
    print(f"📂 결과 저장 경로: {cfg.work_dir}")
    runner.train()

if __name__ == '__main__':
    main()