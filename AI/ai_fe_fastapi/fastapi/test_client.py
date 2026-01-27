#!/usr/bin/env python3
"""
테스트 클라이언트

이 스크립트는 전체 시스템을 테스트하기 위한 유틸리티입니다.
WebSocket 프레임 수신을 시뮬레이션하거나 API를 테스트합니다.

사용법:
    # API 테스트 (Spring Boot와 동일한 스펙)
    python test_client.py --mode api --session-id store_105

    # WebSocket 상태 모니터링
    python test_client.py --mode ws-monitor

    # 가짜 프레임 전송 (Selenium 없이 테스트)
    python test_client.py --mode fake-frames --session-id store_105
"""
import argparse
import asyncio
import json
import base64
import numpy as np
import cv2
import httpx
import websockets
from datetime import datetime


async def test_api(session_id: str, cameras: list = None):
    """
    API 테스트 (Spring Boot와 동일한 스펙)

    Request Body:
    {
        "sessionId": "store_105",
        "cameras": ["KIOSK", "MAIN_HALL"]
    }
    """
    base_url = "http://localhost:8000"
    cameras = cameras or ["KIOSK", "MAIN_HALL"]

    async with httpx.AsyncClient() as client:
        # 1. 헬스 체크
        print("\n" + "=" * 50)
        print("[1] Health Check")
        print("=" * 50)
        resp = await client.get(f"{base_url}/health")
        print(f"Status: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")

        # 2. 분석 시작 (Spring Boot와 동일한 스펙)
        print("\n" + "=" * 50)
        print(f"[2] Start Analysis")
        print(f"    sessionId: {session_id}")
        print(f"    cameras: {cameras}")
        print("=" * 50)
        resp = await client.post(
            f"{base_url}/analysis/start",
            json={
                "sessionId": session_id,
                "cameras": cameras
            },
            timeout=60.0  # 토큰 발급 + 브라우저 시작에 시간이 걸릴 수 있음
        )
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            print(f"Response: {json.dumps(resp.json(), indent=2)}")
        else:
            print(f"Error: {resp.text}")

        # 3. 상태 확인
        print("\n" + "=" * 50)
        print("[3] Check Status")
        print("=" * 50)
        resp = await client.get(f"{base_url}/analysis/status")
        print(f"Status: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")


async def monitor_websocket():
    """WebSocket 상태 모니터링"""
    uri = "ws://localhost:8000/ws/status"
    print(f"\nConnecting to {uri}...")

    try:
        async with websockets.connect(uri) as ws:
            print("Connected! Monitoring status updates...\n")
            while True:
                data = await ws.recv()
                msg = json.loads(data)
                timestamp = datetime.now().strftime("%H:%M:%S")
                print(f"[{timestamp}] {json.dumps(msg, indent=2)}")
    except Exception as e:
        print(f"Error: {e}")


async def send_fake_frames(session_id: str, count: int = 100, fps: int = 10, camera_role: str = "KIOSK"):
    """
    가짜 프레임 전송 (AI Viewer/Selenium 없이 테스트)

    이 함수는 테스트용 이미지를 생성하여
    WebSocket으로 직접 전송합니다.

    FastAPI에서 프레임 수신이 정상 동작하는지 확인할 때 사용합니다.
    """
    uri = "ws://localhost:8000/ws/frame"
    print(f"\nConnecting to {uri}...")

    try:
        async with websockets.connect(uri) as ws:
            print(f"Connected!")
            print(f"Sending {count} fake frames at {fps}fps...")
            print(f"Session: {session_id}, Camera: {camera_role}\n")

            interval = 1.0 / fps

            for i in range(count):
                # 테스트 이미지 생성 (컬러 그라데이션)
                img = np.zeros((480, 640, 3), dtype=np.uint8)

                # 프레임 번호에 따른 색상 변화
                hue = int((i * 3) % 180)
                img[:] = [hue, 200, 200]
                img = cv2.cvtColor(img, cv2.COLOR_HSV2BGR)

                # 프레임 번호 텍스트 추가
                cv2.putText(
                    img,
                    f"Frame {i + 1}/{count}",
                    (200, 220),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.5,
                    (255, 255, 255),
                    3
                )
                cv2.putText(
                    img,
                    f"Session: {session_id}",
                    (100, 280),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )
                cv2.putText(
                    img,
                    f"Camera: {camera_role}",
                    (100, 320),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )
                cv2.putText(
                    img,
                    datetime.now().strftime("%H:%M:%S.%f")[:-3],
                    (220, 380),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 255),
                    2
                )

                # JPEG 인코딩 -> Base64
                _, buffer = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 80])
                base64_image = base64.b64encode(buffer).decode('utf-8')

                # 프레임 데이터 구성
                frame_data = {
                    "sessionId": session_id,
                    "cameraRole": camera_role,
                    "timestamp": int(datetime.now().timestamp() * 1000),
                    "image": f"data:image/jpeg;base64,{base64_image}"
                }

                # 전송
                await ws.send(json.dumps(frame_data))

                # 진행률 표시 (10프레임마다)
                if (i + 1) % 10 == 0:
                    print(f"  Sent {i + 1}/{count} frames")

                await asyncio.sleep(interval)

            print(f"\nDone! Sent {count} frames.")
            print("Check FastAPI terminal for [Frame] logs.")

    except Exception as e:
        print(f"Error: {e}")


async def stop_analysis(session_id: str):
    """분석 종료"""
    base_url = "http://localhost:8000"

    async with httpx.AsyncClient() as client:
        print(f"\nStopping analysis for session: {session_id}")
        resp = await client.post(
            f"{base_url}/analysis/stop",
            json={"sessionId": session_id}
        )
        print(f"Status: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")


def main():
    parser = argparse.ArgumentParser(description="AI Frame Analysis Test Client")
    parser.add_argument(
        "--mode",
        choices=["api", "ws-monitor", "fake-frames", "stop"],
        default="api",
        help="Test mode"
    )
    parser.add_argument(
        "--session-id",
        default="store_105",
        help="OpenVidu session ID (default: store_105)"
    )
    parser.add_argument(
        "--cameras",
        nargs="+",
        default=["KIOSK", "MAIN_HALL"],
        help="Camera roles (default: KIOSK MAIN_HALL)"
    )
    parser.add_argument(
        "--count",
        type=int,
        default=100,
        help="Number of fake frames to send (default: 100)"
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=10,
        help="Frames per second for fake frames (default: 10)"
    )
    parser.add_argument(
        "--camera-role",
        choices=["KIOSK", "MAIN_HALL"],
        default="KIOSK",
        help="Camera role for fake frames (default: KIOSK)"
    )

    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("  VODA AI Frame Analysis - Test Client")
    print("=" * 60)

    if args.mode == "api":
        asyncio.run(test_api(args.session_id, args.cameras))
    elif args.mode == "ws-monitor":
        asyncio.run(monitor_websocket())
    elif args.mode == "fake-frames":
        asyncio.run(send_fake_frames(
            args.session_id,
            args.count,
            args.fps,
            args.camera_role
        ))
    elif args.mode == "stop":
        asyncio.run(stop_analysis(args.session_id))


if __name__ == "__main__":
    main()
