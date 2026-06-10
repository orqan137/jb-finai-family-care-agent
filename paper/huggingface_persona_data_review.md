# HuggingFace Persona/Finance 데이터 검토

## 결론

HuggingFace에는 persona 관련 데이터가 여러 개 있지만, 우리 가족 LifeLong WM Agent의 **가족 구성원 배경 seed**로는 `nvidia/Nemotron-Personas-Korea`가 가장 적합하다.

이유:

- 한국어 persona 100만 건 규모
- 연령, 직업, 지역, 가족형태, 주거형태 등 가족 WM 시나리오에 필요한 demographic 필드 포함
- CC BY 4.0 라이선스
- 금융 거래/자산 데이터는 없으므로, 금융 이벤트는 별도로 합성해야 함

## 받은 파일

| 파일 | 설명 |
| --- | --- |
| `data/huggingface/personas/nvidia_nemotron_personas_korea/raw/nemotron_personas_korea_sampled_rows.json` | 여러 offset에서 뽑은 원본 샘플 |
| `data/huggingface/personas/nvidia_nemotron_personas_korea/processed/family_lifecycle_persona_seeds.json` | 데모용 생애주기 균형 seed 170개 |
| `jb-finai-family-care-agent-be/data/personas/nvidia_persona_family_balanced_seeds.json` | 백엔드 실행용 동기화 seed |

균형 seed 분포:

```text
teen: 20
young_adult: 50
middle_age_manager: 50
elder_parent: 50
```

## 함께 검토한 데이터셋

| 데이터셋 | 용도 판단 |
| --- | --- |
| `nvidia/Nemotron-Personas-Korea` | 가족 구성원 persona seed로 가장 적합 |
| `NLPBada/korean-persona-chat-dataset` | 한국어 persona 대화 말투 참고용 |
| `NLPBada/korean-persona-chat-dataset-v2` | 한국어 persona 대화 말투 참고용 |
| `ANTEGRAL/korean-persona-chat-v1` | 규모가 작아 보조 참고 |
| `GYPCC2/korean-tutoring-persona-dataset` | 교육/튜터링 말투 참고 가능 |
| `nmixx-fin/opensource_korean_finance_datasets` | persona가 아니라 금융 RAG/지식 후보 |
| `KFTC-MLP/finance_korean_QA_w_rp_text` | persona가 아니라 금융 QA/RAG 후보 |

## MVP 적용 방식

1. NVIDIA persona에서 가족 구성원 배경을 뽑는다.
2. 연령에 따라 `teen`, `young_adult`, `middle_age_manager`, `elder_parent`로 분류한다.
3. 대회 데이터가 제공되지 않으므로 자산, 거래, 보험, 건강 이벤트는 합성한다.
4. 합성 금융 데이터에는 개인별 `visibility`, `consent_scope`, `purpose`를 붙인다.
5. Agent trace에 persona seed 출처와 생애주기 분포를 남긴다.

## 주의

NVIDIA persona는 실제 금융 데이터가 아니다. 따라서 이 데이터만으로 자산분석을 했다고 말하면 안 된다. 제안서에서는 **공개 persona 데이터 기반 가상 가족 생성 + 합성 금융 이벤트 기반 Agent 시연**이라고 표현하는 편이 안전하다.
