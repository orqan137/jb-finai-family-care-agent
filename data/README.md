# Data

이 폴더는 **수집 원본과 외부 데이터 작업 공간**입니다. 레포에 포함되는 실행 데이터는 백엔드 폴더의 `data/` 아래에 따로 동기화되어 있습니다.

## 포함하는 데이터 성격

| 구분 | 설명 | Git 포함 여부 |
| --- | --- | --- |
| Persona seed | NVIDIA Nemotron-Personas-Korea에서 추출한 생애주기별 가상 인물 seed | 가공본만 포함 |
| Synthetic finance events | 가족 구성원, 거래, 자산, 보험, 건강, 상담 이력으로 구성한 데모 데이터 | 백엔드 `data/demo_data.json`에 포함 |
| HuggingFace raw/cache | 원본 rows, metadata, 후보 데이터셋 샘플 | 제외 |
| Competition downloads | 대회 양식, 안내 PDF, 웹 스냅샷 | 제외 |
| Submission artifacts | 제안서 PDF/PPTX, 기능명세서 DOCX/PDF | 제외 |

## 백엔드 실행 데이터

백엔드가 직접 읽는 데이터는 아래 위치에 있습니다.

```text
jb-finai-family-care-agent-be/data/demo_data.json
jb-finai-family-care-agent-be/data/personas/nvidia_persona_family_balanced_seeds.json
```

`demo_data.json`은 실제 금융정보가 아니라 시연용 합성 데이터입니다.

- 가족 구성원 4명
- 동의 범위 정책
- 장기 메모리 seed
- 거래/자산/건강/보험 이벤트
- 상속/증여 준비 체크 정보
- 전담 은행원 배정
- 최근 상담 이력

## Persona Seed

사용한 공개 데이터셋:

```text
nvidia/Nemotron-Personas-Korea
```

역할:

- 금융 데이터 자체가 아니라 가상 인물의 생활 배경과 말투 seed로 사용
- 금융 자산, 거래, 보험, 세금 정보는 포함하지 않음
- 대회 시연에서는 이 persona seed 위에 합성 금융 이벤트를 붙여 사용

가공본 분포:

```text
teen: 20
young_adult: 50
middle_age_manager: 50
elder_parent: 50
```

## 제외하는 파일

대회 양식, 상세 안내 PDF, 제안서/PPT, 기능명세서 같은 제출 산출물은 코드 레포의 데이터로 취급하지 않습니다. 해당 파일은 로컬 작업에는 남아 있을 수 있지만 `.gitignore`로 제외합니다.

## 재생성 스크립트

```text
scripts/fetch_huggingface_data.py
```

이 스크립트는 `.env`의 `HF_TOKEN`을 사용해 HuggingFace persona 후보를 수집하고, 백엔드 실행용 persona seed JSON을 갱신합니다.
