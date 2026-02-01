#!/usr/bin/env python3
"""
H264 코덱 테스트 스크립트

FFmpeg subprocess H264 인코딩 기능을 테스트합니다.
"""
import cv2
import numpy as np
import sys
import os

# 부모 디렉토리를 path에 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.recording_service import FullSessionRecorder

def test_h264_encoding():
    """FFmpeg subprocess를 이용한 H264 인코딩 테스트"""
    print("🎬 H264 코덱 인코딩 테스트 시작...")
    
    # 테스트 레코더 생성
    recorder = FullSessionRecorder("test_h264_session", save_root="test_recordings")
    
    # 녹화 시작
    width, height, fps = 640, 480, 30
    recorder.start_recording(width, height, fps, video_id=None, request_video_id=False)
    
    # 90개 프레임 생성 (30fps 기준 3초)
    print(f"📹 {90}개 테스트 프레임 생성 중...")
    for i in range(90):
        # 테스트 프레임 생성 (그라데이션)
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        # 움직이는 사각형 추가
        x = int((i / 90) * width)
        cv2.rectangle(frame, (x, 100), (x+50, 200), (0, 255, 0), -1)
        cv2.putText(frame, f"Frame {i+1}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        recorder.write_frame(frame)
    
    # 녹화 중지
    video_path, json_path = recorder.stop_recording(auto_upload=False)
    
    print(f"\n✅ 녹화 완료!")
    print(f"📁 비디오: {video_path}")
    print(f"📄 메타데이터: {json_path}")
    
    # 파일 존재 확인
    if os.path.exists(video_path):
        file_size = os.path.getsize(video_path) / 1024  # KB
        print(f"📊 파일 크기: {file_size:.2f} KB")
        
        # 코덱 확인
        cap = cv2.VideoCapture(video_path)
        fourcc = int(cap.get(cv2.CAP_PROP_FOURCC))
        codec = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])
        print(f"🎥 코덱: {codec}")
        cap.release()
        
        print("\n✨ H264 인코딩 테스트 성공!")
        return True
    else:
        print("\n❌ H264 인코딩 테스트 실패: 비디오 파일이 생성되지 않았습니다")
        return False

if __name__ == "__main__":
    success = test_h264_encoding()
    sys.exit(0 if success else 1)
