# Agent 장기 메모리 관리 스타일과 페르소나 데이터 활용

대회 방향: 지정주제 1, LifeLong WM AI Agent  
서비스 방향: 개인 라이프케어 WM Agent

## 1. 장기 메모리 관리 스타일 요약

| 계열 | 대표 연구/시스템 | 메모리 관리 방식 | 우리 MVP 적용 |
| --- | --- | --- | --- |
| Virtual context/paging | MemGPT | LLM의 제한된 context를 OS 메모리처럼 관리한다. 핵심 메모리, 대화 회상 메모리, 장기 보관 메모리를 나누고 필요한 정보를 context로 paging한다. | 고객 기본 프로필은 core memory, 거래/상담 이력은 recall memory, 오래된 문서/정책은 archival memory로 분리 |
| Episodic + semantic compression | HERMES | 긴 흐름을 episode 단위로 압축하고, semantic retriever로 거시적 의미 정보를 검색한다. 원래는 long-form video 이해용이지만 장기 사건 흐름 관리에 응용 가능하다. | 고객 생애 이벤트를 월별 episode로 압축하고, “최근 위험”, “반복 지출”, “가족 부양” 같은 semantic tag로 검색 |
| Memory stream + reflection | Generative Agents | 관찰을 memory stream에 저장하고, relevance/recency/importance로 검색한다. 일정 수준 이상 중요 기억은 reflection으로 고수준 요약을 만든다. | 거래·상담·위험 이벤트를 저장하고, “생활비 불안”, “피싱 취약”, “현금흐름 악화” 같은 reflection 생성 |
| Cognitive memory taxonomy | CoALA | working memory, episodic memory, semantic memory, procedural memory로 agent 기억을 분류한다. | 현재 상담은 working, 고객 사건은 episodic, 금융 지식은 semantic, 분석 절차는 procedural로 구현 |
| Verbal reinforcement memory | Reflexion | 실패한 시도나 평가 결과를 자연어 lesson으로 저장하고 다음 episode에서 사용한다. | 이전 조언이 부적절했거나 고객이 이해하지 못한 경우 “다음부터 더 쉬운 말로 설명” 같은 lesson 저장 |
| Skill/procedure library | Voyager류 lifelong learning | 성공한 행동 절차를 skill library로 저장해 다음 문제에 재사용한다. | “고액 이체 위험 점검 절차”, “연금 부족 분석 절차”, “보호자 알림 절차”를 재사용 가능한 workflow로 저장 |
| Persona-conditioned action | PersonaAgent | episodic/semantic memory에서 사용자별 persona를 만들고, persona가 agent action을 제어한다. | 고객별 위험성향, 설명 선호, 보호자 동의 상태가 추천/설명/상담 연결을 바꾸게 함 |
| Graph/user model memory | Memoria | 세션 요약과 knowledge graph 기반 사용자 모델을 결합해 지속적 개인화를 만든다. | 고객, 가족, 계좌, 보험, 연금, 지출 항목을 graph처럼 연결해 이유를 설명 |
| Hierarchical recommender memory | MARS/agentic recommender | event memory, preference memory, profile memory를 나누고 extraction, reinforcement, weakening, consolidation, forgetting, resynthesis lifecycle을 둔다. | raw 거래 이벤트 -> 금융 선호/위험 chunk -> 장기 고객 프로필로 승격. 반대 증거가 생기면 약화/망각 |
| Flat vector memory | 일반 RAG memory | 모든 과거 기록을 embedding DB에 넣고 유사도 검색한다. 구현은 쉽지만 오래된 정보/중요 정보/현재 정보 구분이 약하다. | 단독 사용은 피하고, policy/RAG 검색과 보조 recall 용도로만 사용 |

## 2. 우리 Agent에 맞는 메모리 설계

가장 적합한 구조는 `MemGPT + Generative Agents + MARS` 혼합형이다.

```text
Working Memory
  현재 대화, 방금 입력된 문자/거래/요청

Event Memory
  월별 거래, 연금 입금, 의료비 지출, 대출 상환, 상담 기록, 피싱 의심 이벤트

Preference Memory
  안정성 선호, 유동성 필요, 설명 방식, 보호자 동행 여부, 디지털 사용 난이도

Profile Memory
  "이 고객은 어떤 금융 생활 상태인가"에 대한 장기 자연어 요약

Policy/RAG Memory
  상품 설명, 금융소비자보호 기준, 내부 상담 기준, 피싱 사례

Procedure Memory
  현금흐름 분석 절차, 이상거래 점검 절차, 상담 연결 절차
```

## 3. 메모리 lifecycle

| 단계 | 동작 | 예시 |
| --- | --- | --- |
| Observe | 새 이벤트 저장 | “6월 의료비 42만 원 발생”, “낯선 계좌로 300만 원 이체 시도” |
| Retrieve | 관련 기억 검색 | 최근 3개월 지출, 과거 피싱 경고, 보호자 동의 상태 |
| Extract | 이벤트에서 의미 추출 | “의료비 지출 증가”, “유동성 압박 가능성” |
| Reinforce | 반복 증거 강화 | 3개월 연속 생활비 초과 지출이면 위험 선호/현금흐름 메모리 강화 |
| Weaken | 반대 증거로 약화 | 과거에는 상담 선호였지만 최근 앱 사용 성공이 늘면 디지털 난이도 낮춤 |
| Consolidate | 유사 기억 병합 | 여러 병원비 이벤트를 “상반기 의료비 증가”로 요약 |
| Forget/Archive | 오래되거나 낮은 관련도 정보 보관 | 2년 전 일회성 소비는 archival로 이동 |
| Reflect | 고수준 통찰 생성 | “이 고객은 갑작스러운 의료비에 취약하므로 비상금 관리가 우선” |
| Plan | 다음 행동 결정 | 상담 연결, 보호자 확인, 지출 점검, 쉬운 설명 |
| Audit | trace 기록 | 어떤 기억과 도구를 근거로 판단했는지 남김 |

## 4. NVIDIA Nemotron-Personas 데이터 사용 가능 여부

가능하다. 특히 우리 대회에는 `nvidia/Nemotron-Personas-Korea`가 가장 적합하다.

확인한 내용:

- Hugging Face 경로: `nvidia/Nemotron-Personas-Korea`
- 언어: Korean
- 크기: train 1,000,000 rows
- 포맷: parquet
- 라이선스: CC BY 4.0
- 주요 필드: `persona`, `professional_persona`, `family_persona`, `cultural_background`, `skills_and_expertise`, `hobbies_and_interests`, `career_goals_and_ambitions`, `sex`, `age`, `marital_status`, `family_type`, `housing_type`, `education_level`, `occupation`, `district`, `province`, `country`
- 한국 실제 인구통계학적, 지리적, 성격 특성 분포를 기반으로 합성된 데이터셋이라고 설명되어 있다.
- 상업/비상업 용도로 자유롭게 사용 가능하다고 설명되어 있다. 단, CC BY 4.0이므로 출처 표기는 해야 한다.

주의:

- 데이터셋 설명에 따르면 금융, 헬스케어 등 enterprise 고객과 주로 관련된 특화 페르소나는 제외되어 있다.
- 따라서 이 데이터는 “사람/생활 페르소나 seed”로 쓰고, 금융 자산/연금/거래/보험/대출/피싱 이벤트는 우리가 별도로 합성해야 한다.
- dataset-server를 빠르게 여러 번 호출하면 429 rate limit이 걸릴 수 있다. 전체 다운로드도 약 2GB라서 MVP에는 streaming 또는 소량 샘플링이 적합하다.

## 5. 추천 데이터 구성

Nemotron-Personas-Korea에서 가져올 것:

- 나이
- 성별
- 지역
- 가족 구성
- 주거 형태
- 직업/무직/은퇴 상태
- 생활 습관
- 취미와 관심사
- 목표와 걱정
- 문화적 배경

우리가 합성해서 붙일 것:

- 월 소득/연금
- 고정 지출
- 변동 지출
- 금융 자산
- 대출 잔액
- 보험료/보장 상태
- 최근 거래 내역
- 이상거래 후보
- 보호자 연락 동의
- 상담 선호도
- 디지털 금융 숙련도
- 투자 위험성향

## 6. 샘플 로딩 방식

전체 다운로드:

```python
from datasets import load_dataset

dataset = load_dataset("nvidia/Nemotron-Personas-Korea")
print(dataset["train"].column_names)
```

MVP 권장 방식, streaming:

```python
from datasets import load_dataset

dataset = load_dataset("nvidia/Nemotron-Personas-Korea", split="train", streaming=True)

selected = []
for row in dataset:
    if row["age"] >= 60 and row["province"] in {"전북", "전남", "광주"}:
        selected.append(row)
    if len(selected) >= 20:
        break
```

Hugging Face dataset-server로 소량 확인:

```text
https://datasets-server.huggingface.co/rows?dataset=nvidia/Nemotron-Personas-Korea&config=default&split=train&offset=0&length=3
```

## 7. MVP 가상 고객 생성 파이프라인

```text
Nemotron persona row
  -> persona normalizer
  -> financial profile generator
  -> monthly transaction generator
  -> risk event injector
  -> memory store initializer
  -> LifeCareOrchestrator demo
```

예시:

```json
{
  "persona_seed": "70대 광주 거주, 배우자와 거주, 하역 일을 오래 한 성실한 인물",
  "financial_profile": {
    "monthly_pension": 780000,
    "part_time_income": 400000,
    "fixed_expense": 920000,
    "medical_expense_avg": 180000,
    "liquid_assets": 7200000,
    "loan_payment": 0,
    "risk_preference": "very_conservative",
    "digital_literacy": "low",
    "guardian_contact_allowed": true
  },
  "risk_events": [
    "낯선 계좌로 300만 원 이체 요청 문자",
    "최근 의료비 2개월 연속 증가",
    "생활비 지출이 연금 수입을 초과"
  ]
}
```

## 8. 결론

Nemotron-Personas-Korea는 우리 MVP의 “가짜 고객 인물성”을 만드는 데 충분히 좋다.  
하지만 금융 데이터는 제공하지 않으므로, 우리는 페르소나를 기반으로 합성 금융 이벤트를 붙여야 한다.

가장 설득력 있는 데모는 다음이다:

1. 한국 고령/준고령 페르소나 5명을 가져온다.
2. 각자 다른 금융 생활 이벤트를 합성한다.
3. Agent가 장기 메모리를 만들고, 월별 변화에 따라 조언을 바꾼다.
4. 위험 상황에서는 보호자/상담 연결로 넘긴다.
5. 모든 판단 trace를 남긴다.

