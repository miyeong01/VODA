# E105 보다 프로젝트 AI 저장소입니다.

## python 3.10
## Miniforge환경에서 빌드

## 가상환경 설정법

### 저장 yml파일 생성
```miniforge
conda env export --no-builds > environment.yml
```

### 생성(다운)
```miniforge
# 신규생성
conda env create -f environment.yml

# 기존에 있는 경우 업데이트
conda env update --file environment.yml --prune
```

## 서버 실행
```bash
#main.py가 있는 위치에서
uvicorn main:app --reload
```