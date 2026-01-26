import cv2
import os
import random
import xml.etree.ElementTree as ET

class ClipGenerator:
    def __init__(self, clip_duration=5, stride=5, max_clips=3):
        """
        :param clip_duration: 클립 길이 (초)
        :param stride: 정상 클립 탐색 간격 (초)
        :param max_clips: 영상 하나당 뽑을 최대 정상 클립 개수
        """
        self.clip_duration = clip_duration
        self.stride = stride
        self.max_clips = max_clips

    def _get_theft_intervals(self, xml_path):
        """ XML에서 절도 구간(Start, End 프레임) 파싱 """
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            starts, ends = [], []

            for track in root.findall(".//track"):
                label = track.get("label")
                node = track.find("box") or track.find("points")
                if node is None: continue
                
                frame = int(node.get("frame"))
                if label == "theft_start":
                    starts.append(frame)
                elif label == "theft_end":
                    ends.append(frame)

            starts.sort()
            ends.sort()

            intervals = []
            for s in starts:
                # 시작점보다 뒤에 있는 가장 가까운 종료점 매칭
                valid_ends = [e for e in ends if e > s]
                if valid_ends:
                    intervals.append((s, valid_ends[0]))
                else:
                    # 종료점이 없으면 시작점 + 10초(300프레임) 강제 할당 (안전장치)
                    intervals.append((s, s + 300))
            return intervals
        except Exception as e:
            print(f"⚠️ XML 파싱 에러 ({os.path.basename(xml_path)}): {e}")
            return []

    def _is_overlapping(self, start, end, forbidden_intervals):
        for f_s, f_e in forbidden_intervals:
            if max(start, f_s) < min(end, f_e):
                return True
        return False

    def _save_clip(self, cap, start_f, end_f, output_path):
        """ 실제 영상을 잘라서 저장하는 함수 """
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')

        # 폴더 생성
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)

        curr = start_f
        while curr <= end_f:
            ret, frame = cap.read()
            if not ret: break
            out.write(frame)
            curr += 1
        out.release()

    def process_video(self, video_path, xml_path, output_root, mode="normal"):
        """
        :param mode: 'normal' (정상 랜덤 추출) 또는 'theft' (절도 구간 추출)
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened(): return 0

        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps == 0: fps = 30.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # XML에서 절도 구간 가져오기
        theft_intervals = self._get_theft_intervals(xml_path)
        
        saved_count = 0
        filename = os.path.splitext(os.path.basename(video_path))[0]

        # ---------------------------------------------------------
        # MODE 1: 절도(Theft) 클립 추출
        # ---------------------------------------------------------
        if mode == "theft":
            for idx, (s, e) in enumerate(theft_intervals):
                # 절도 구간은 그대로 저장 (필요시 앞뒤 padding 추가 가능)
                save_name = f"{filename}_theft_{s}_{e}.mp4"
                save_path = os.path.join(output_root, "theft", save_name)
                self.save_clip(cap, s, e, save_path)
                saved_count += 1

        # ---------------------------------------------------------
        # MODE 2: 정상(Normal) 클립 추출 (랜덤 샘플링)
        # ---------------------------------------------------------
        elif mode == "normal":
            clip_frames = int(fps * self.clip_duration)
            stride_frames = int(fps * self.stride)
            
            candidates = []
            curr = 0
            while curr + clip_frames < total_frames:
                end = curr + clip_frames
                # 절도 구간과 겹치지 않으면 후보 등록
                if not self._is_overlapping(curr, end, theft_intervals):
                    candidates.append((curr, end))
                curr += stride_frames
            
            # 랜덤 샘플링
            if len(candidates) > self.max_clips:
                selected = random.sample(candidates, self.max_clips)
            else:
                selected = candidates
            
            selected.sort()
            
            for s, e in selected:
                save_name = f"{filename}_normal_{s}_{e}.mp4"
                save_path = os.path.join(output_root, "normal", save_name)
                self._save_clip(cap, s, e, save_path)
                saved_count += 1
                
        cap.release()
        return saved_count