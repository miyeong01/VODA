import xml.etree.ElementTree as ET
import glob
import os

# XML 파일 경로 (사용자 설정에 맞게 수정)
XML_ROOT = r"G:/내 드라이브/SSAFY_PJT_VODA/dataset/238-2.실내(편의점, 매장) 사람 이상행동 데이터/01-1.정식개방데이터/Test"

print("XML 구조 정밀 분석 중...")
xml_files = glob.glob(os.path.join(XML_ROOT, '**/*.xml'), recursive=True)

found = False
for xml_file in xml_files:
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        # 모든 트랙을 뒤지면서 'start'나 'end'가 포함된 라벨을 찾습니다.
        for track in root.findall('track'):
            label = track.get('label')
            if label and ('theft' in label or 'broken' in label):
                print("\n" + "="*50)
                print(f"🚨 발견된 파일: {os.path.basename(xml_file)}")
                print(f"🚨 발견된 라벨: {label}")
                print("-" * 20)
                
                # 해당 track 태그의 내부 구조를 그대로 출력
                xml_string = ET.tostring(track, encoding='unicode')
                print(xml_string) 
                print("="*50)
                
                found = True
                break # 하나만 찾으면 멈춤
    except:
        continue
    if found: break

if not found:
    print("❌ 절도/파손 관련 라벨을 찾지 못했습니다.")