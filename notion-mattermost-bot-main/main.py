import os
import requests
import json

# 환경 변수에서 값을 가져옵니다 (보안 유지)
NOTION_TOKEN = os.environ.get("NOTION_TOKEN")
DATABASE_ID = os.environ.get("DATABASE_ID")
MATTERMOST_URL = os.environ.get("MATTERMOST_URL")
# ----------------------------------------
headers = {
    "Authorization": "Bearer " + NOTION_TOKEN,
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}


def get_page_content(page_id):
    """자식 블록을 재귀적으로 탐색하여 모든 텍스트를 추출합니다."""
    url = f"https://api.notion.com/v1/blocks/{page_id}/children"
    response = requests.get(url, headers=headers)
    data = response.json()
    
    content_text = ""
    
    for block in data.get("results", []):
        block_type = block.get("type")
        
        # 1. 텍스트가 있는 블록들 처리
        if block_type in ["paragraph", "callout", "heading_1", "heading_2", "heading_3", "bulleted_list_item", "numbered_list_item"]:
            rich_texts = block[block_type].get("rich_text", [])
            for rt in rich_texts:
                content_text += rt.get("plain_text", "")
            content_text += "\n"
            
            # 콜아웃(aside) 뒤에는 구분선을 넣어 가독성을 높임
            if block_type == "callout":
                content_text += "---\n"

        # 2. ★ 핵심: 자식 블록이 있는 경우 (column_list, column 등) 재귀 호출
        if block.get("has_children"):
            child_text = get_page_content(block["id"]) # 자식 ID로 다시 함수 호출
            content_text += child_text

    return content_text


def format_kpt_content(raw_content):
    """추출된 원본 텍스트를 Mattermost용 Markdown으로 예쁘게 가공합니다."""
    lines = raw_content.split('\n')
    formatted_parts = []
    
    for line in lines:
        line = line.strip()
        if not line: continue
        
        # 1. 이름 섹션 (구분선과 함께 강조)
        if "---" in line:
            continue
        elif not any(keyword in line for keyword in ["KEEP:", "PROBLEM:", "TRY:"]):
            formatted_parts.append(f"\n### 👤 **{line}**")
            formatted_parts.append("---")
        
        # 2. KPT 항목별 아이콘 및 강조 적용
        elif "KEEP:" in line:
            formatted_parts.append(f"> ✅ **KEEP**\n> {line.replace('KEEP:', '').strip()}")
        elif "PROBLEM:" in line:
            formatted_parts.append(f"> 🚨 **PROBLEM**\n> {line.replace('PROBLEM:', '').strip()}")
        elif "TRY:" in line:
            formatted_parts.append(f"> 🚀 **TRY**\n> {line.replace('TRY:', '').strip()}\n")
            
    return "\n".join(formatted_parts)



def send_to_mattermost(page_date, content, link):
    """Mattermost에 가독성 좋게 포맷팅하여 전송"""
    # 텍스트가 너무 길 경우 Mattermost 전송 제한에 걸릴 수 있으므로 적절히 조절
    formatted_text = format_kpt_content(content)
    
    msg_payload = {
        "username": "KPT 회고 봇",
        "icon_url": "https://upload.wikimedia.org/wikipedia/commons/4/45/Notion_app_logo.png",
        "text": f"# 🗓️ {page_date}, 일일회고\n**출처:** [{'notion'}]({link})\n{formatted_text}"
    }
    requests.post(MATTERMOST_URL, json=msg_payload)

def update_notion_checkbox(page_id):
    """알림 보낸 후 체크박스 처리"""
    update_url = f"https://api.notion.com/v1/pages/{page_id}"
    update_payload = {
        "properties": {
            "Mattermost 알림": { "checkbox": True }
        }
    }
    requests.patch(update_url, headers=headers, json=update_payload)

def check_notion_updates():
    """데이터베이스 감시 및 실행 메인 로직"""
    url = f"https://api.notion.com/v1/databases/{DATABASE_ID}/query"
    
    payload = {
        "filter": {
            "property": "Mattermost 알림", 
            "checkbox": {
                "equals": False
            }
        }
    }

    response = requests.post(url, json=payload, headers=headers)
    data = response.json()
    
    pages = data.get("results", [])
    print(f"새로운 변경사항 {len(pages)}건 발견.")

    for page in pages:
        page_id = page["id"]
        
        # 1. 제목 추출 (데이터베이스의 제목 컬럼명이 '이름'인지 확인 필요)
        try:
            # 보통 기본 제목 컬럼은 '이름' 혹은 'Name' 혹은 'title'입니다.
            # 아래 코드는 '이름' 컬럼을 기준으로 작성되었습니다.
            properties = page["properties"]
            title_obj = properties.get("이름") or properties.get("Name") or properties.get("title")
            title = title_obj["title"][0]["text"]["content"]
        except Exception:
            title = "제목 없는 페이지"

        # 2. 날짜 추출 (추가된 부분)
        try:
            date_property = properties.get("날짜")
            # 노션 날짜는 'YYYY-MM-DD' 형식의 문자열로 들어옵니다.
            page_date = date_property["date"]["start"] 
        except:
            # 날짜가 비어있으면 오늘 날짜나 기본 문구로 대체
            from datetime import datetime
            page_date = datetime.now().strftime("%Y-%m-%d")
            
        page_url = page["url"]

        # 2. 본문 내용 가져오기 (추가된 부분)
        content = get_page_content(page_id)

        # 3. Mattermost로 제목 + 내용 전송 (수정된 부분)
        send_to_mattermost(page_date, content, page_url)

        # 4. 중복 알림 방지 체크
        update_notion_checkbox(page_id)

if __name__ == "__main__":
    check_notion_updates()
