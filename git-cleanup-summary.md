# Git 히스토리 정리 요약

## 현황

- 커밋 `c310875d`: `cctvai/` 폴더 파일 삭제 (트래킹 중단)
- 파일은 삭제됐지만 **Git 히스토리에 여전히 남아있음**

## 용량 분석

| 항목 | 크기 |
|------|------|
| `.git` 폴더 전체 | 1.3 GB |
| 전체 `.pth` 파일 (히스토리 포함) | 1.1 GB |
| `cctvai/` 폴더 관련 | 721 MB |

## 히스토리 완전 제거 시

- `cctvai/` 제거 → **약 721 MB 절약**
- 전체 `.pth` 제거 → **약 1.1 GB 절약** (`.git` 약 200 MB로 감소)

## 제거 방법

```bash
# git-filter-repo 사용 (권장)
git filter-repo --path AI/ai_model_test/cctvai/ --invert-paths
```

## 주의사항

- 히스토리 재작성 → 팀원 전원 새로 clone 필요
- 원격 저장소 force push 필요
- **팀 합의 후 진행**
