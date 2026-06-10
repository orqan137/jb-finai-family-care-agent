# JB Fin:AI Family Care Agent

JB금융그룹 Fin:AI Challenge 지정주제 1, **LifeLong WM AI Agent** 제출용 MVP입니다.

이 프로젝트는 개인 자산관리 AI를 가족 단위로 확장합니다. 다만 가족이라고 해서 모든 자산과 거래를 공유하지 않습니다. Agent는 고령 부모, 40대 관리자, 20대 자녀, 10대 자녀의 상황을 따로 판단하고, 필요한 위험 신호만 동의 범위 안에서 연결합니다.

한 줄로 말하면:

> 가족 금융 리스크를 함께 돌보되, 민감정보는 끝까지 개인의 것으로 남기는 Family LifeLong WM Agent.

## 왜 가족 금융 케어인가

중년 가족 관리자는 보통 세 가지를 동시에 떠안습니다.

- 부모님의 금융사기, 의료비, 상속/증여 준비
- 본인의 대출, 은퇴 저축, 부양 부담
- 자녀의 소비 습관, 금융교육, 독립 준비

문제는 이 셋이 서로 연결되어 있으면서도, 공개되어서는 안 되는 정보가 많다는 점입니다. 부모님의 계좌 상세, 성인 자녀의 소비내역, 상담 원문은 가족이라도 함부로 볼 수 없습니다.

그래서 이 MVP는 기능을 많이 붙인 챗봇이 아니라, **Agent가 판단하고 Gate가 지키는 구조**로 만들었습니다.

## 4대 원칙

1. **Agent-first**: 모든 주요 기능은 Agent 실행 단위로 분리하고 trace를 남깁니다.
2. **Privacy-first**: 가족이라도 상세 자산, 거래, 상담 원문은 기본 비공개입니다.
3. **LLM-as-brain**: Gemma가 실행 우선순위, 위험 해석, 다음 행동을 판단합니다.
4. **Tool/Gate 검증**: 계산, 권한 판정, 마스킹은 코드와 tool이 검증하고 제한합니다.

## 핵심 흐름

```mermaid
flowchart LR
    UI["React FE"] --> API["FastAPI Backend"]
    API --> O["FamilyOrchestrator"]
    O --> R["LifeStageRouter"]
    R --> GP["GemmaPlannerAgent"]
    GP --> M["MemoryRouter"]
    M --> MG["MemorySecurityGate"]
    MG --> T["Tool Agents"]
    T --> GR["GemmaRiskReasoningAgent"]
    GR --> G["ConsentPrivacyGate"]
    G --> OUT["Cards · JSON Trace · Reflection Memory"]
```

프레임워크는 직접 쓰지 않았습니다. Hermes, OpenClaw, Letta, LangGraph, AutoGen, CrewAI의 memory/orchestration 패턴을 참고하되, 대회 MVP에 맞게 `custom_lightweight_orchestration`으로 단순화했습니다.

## 에이전트

| Agent | 판단 | 사용하는 데이터/tool | 출력 |
| --- | --- | --- | --- |
| `FamilyOrchestrator` | 이번 요청에서 어떤 Agent를 실행할지 계획 | requester, family profile | execution plan |
| `LifeStageRouter` | 고령 부모/중년 관리자/자녀별 경로 분기 | life_stage, intervention_style | lifecycle routes |
| `GemmaPlannerAgent` | 요청자 맥락을 보고 실행 우선순위와 커뮤니케이션 전략 판단 | family, events, memory tags | LLM execution focus |
| `MemorySecurityGate` | 장기 메모리를 분석용과 응답 노출용으로 분리 | memories, consents | memory disclosure report |
| `FamilyWMInsightAgent` | 가족 전체 WM 리스크 요약 | assets, pension, debt | family WM overview |
| `ParentSafetyAgent` | 고령 부모 이상거래 탐지 | transactions, fraud tool | guardian alert |
| `GemmaRiskReasoningAgent` | tool 관찰값을 읽고 위험도, 알림 대상, 다음 행동 판단 | fraud score, policy, redacted tx | LLM risk reasoning |
| `HealthInsuranceRiskAgent` | 건강/보험 공백을 재무 리스크로 연결 | health, insurance | risk summary |
| `ManagerWMImpactAgent` | 부모 부양이 은퇴 준비에 미치는 영향 판단 | medical spend, retirement tool | saving impact band |
| `EstateTaxReadinessAgent` | 상속/증여 준비 리스크 점검 | estate data, documents | consultation checklist |
| `BankAdvisorHandoffAgent` | 전담 은행원과 상담 이력 연결 | advisors, consultations, consents | next 상담 행동 |
| `ChildFinanceCoachAgent` | 미성년 자녀 용돈 코칭 | allowance transaction | education mission |
| `ConsentPrivacyGate` | 가족 간 정보 공개 범위 판정 | consent policy | redacted output |
| `ReflectionAgent` | 다음 상담에 쓸 기억 저장 | trace | reflection memory |

## 대회 요구 기능 매핑

| 대회 예시 기능 | 구현 |
| --- | --- |
| 자산, 연금, 부동산 통합 분석 | `FamilyWMInsightAgent` |
| 개인별 재무 상황에 맞는 인사이트 | `LifeStageRouter`, `ManagerWMImpactAgent`, `ChildFinanceCoachAgent` |
| 이상거래 탐지 및 가족/보호자 알림 | `ParentSafetyAgent`, `ConsentPrivacyGate` |
| 건강, 보험 등 이종 데이터 연계 | `HealthInsuranceRiskAgent` |
| 사용자 특성별 대화/안내 방식 조정 | 생애주기별 `intervention_style` |
| Agent 서비스 구현 | `agent_graph`, `execution_plan`, `trace`, `artifacts` |

추가 차별점으로 전담 은행원 handoff, 상담 이력 보호, 장기 메모리 보안, 상속/증여 준비 triage를 넣었습니다.

## 페르소나

일부러 작게 유지했습니다. 넓게 늘리는 대신, 같은 가족 안에서 공개 범위가 갈리는 상황을 깊게 보여줍니다.

| ID | 역할 | 핵심 상황 | 공개 정책 |
| --- | --- | --- | --- |
| `admin_01` | 40대 가족 관리자 | 부모 부양, 자녀 교육비, 본인 은퇴 준비 | 가족 리스크 요약만 확인 |
| `parent_01` | 고령 부모 | 보이스피싱 의심 이체, 의료비 증가 | 보호자에게 알림 요약 가능 |
| `child_20` | 20대 성인 자녀 | 청년 저축, 소비 습관, 원거리 거주 | 본인 동의 전 부모에게 비공개 |
| `child_10` | 10대 미성년 자녀 | 용돈 관리, 금융교육 | 보호자에게 교육 결과 요약 |

상담원도 최소 인원만 둡니다.

| 대상 | 전담 상담원 | 역할 |
| --- | --- | --- |
| 고령 부모 | 박지훈 | 금융사기 예방, 쉬운 설명, 보호자 동석 상담 |
| 40대 관리자 | 오세린 | 가족 WM, 은퇴/부양/상속 준비 조율 |
| 20대/10대 자녀 | 정하늘 | 청년 자산형성, 비대면 상담, 금융교육 |

## 빠른 실행

백엔드:

```powershell
cd jb-finai-family-care-agent-be
python -m pip install -r requirements.txt
python -m src.app.main --web --port 8000
```

프론트:

```powershell
cd jb-finai-family-care-agent-fe
npm install
npm run dev
```

접속:

```text
React FE:     http://127.0.0.1:5173
Backend UI:   http://127.0.0.1:8000
Swagger Docs: http://127.0.0.1:8000/docs
```

CLI로 바로 실행:

```powershell
cd jb-finai-family-care-agent-be
python -m src.app.main --no-save
```

현재 데모는 기본으로 임시 Gemma/vLLM 호환 endpoint를 사용합니다.

```text
GEMMA_BASE_URL=http://113.198.66.78:13127/v1
GEMMA_MODEL=google/gemma-4-E2B-it
```

Gemma는 `GemmaPlannerAgent`와 `GemmaRiskReasoningAgent`에서 판단을 수행합니다. 네트워크나 모델 오류가 있어도 fallback 판단으로 trace 구조는 유지됩니다.

## Agent 판단 파이프라인

```mermaid
sequenceDiagram
    participant User as 요청자
    participant Planner as GemmaPlannerAgent
    participant Memory as MemorySecurityGate
    participant Tools as Financial Tools
    participant Reasoner as GemmaRiskReasoningAgent
    participant Gate as ConsentPrivacyGate
    participant Output as Response

    User->>Planner: 가족 구성원과 이벤트 맥락
    Planner->>Memory: 우선순위와 커뮤니케이션 전략
    Memory->>Tools: 노출 가능한 기억과 분석용 기억 분리
    Tools->>Reasoner: 이상거래 점수, 보험/은퇴/상속 관찰값
    Reasoner->>Gate: 위험 해석과 다음 행동
    Gate->>Output: 동의 범위 내 마스킹 응답과 trace
```

## API

```text
GET  /health
POST /agent/run
GET  /persona/summary
GET  /memory/reflections
```

요청 예시:

```json
{
  "requester_id": "admin_01"
}
```

응답에는 `answer`, `decision_summary`, `artifacts`, `trace`가 함께 들어갑니다. 심사와 시연에서는 `trace`를 열어 Agent가 어떤 판단을 했는지 보여주면 됩니다.

## 테스트

```powershell
cd jb-finai-family-care-agent-be
python -m unittest tests.test_persona_orchestration
```

테스트하는 것:

- 가족 관리자는 부모 이상거래 알림을 받지만 금액/수취인은 마스킹됩니다.
- 고령 부모 본인은 자기 의심거래 상세를 볼 수 있습니다.
- 성인 자녀의 소비내역과 상담 이력은 부모에게 비공개입니다.
- 미성년 자녀는 본인 용돈 코칭을 받고, 보호자는 요약만 봅니다.
- 모든 페르소나 실행에서 `agent_graph`, `execution_plan`, `trace`가 유지됩니다.

## 데이터

대회에서 별도 데이터는 제공되지 않았기 때문에 다음 구성을 씁니다.

- 공개 persona seed: NVIDIA Nemotron-Personas-Korea 기반 가상 인물 seed
- 합성 금융 데이터: 가족 구성원, 거래, 자산, 보험, 건강 이벤트
- 합성 상담 데이터: 전담 은행원 배정, 최근 상담 이력, 다음 행동
- 실제 개인정보 없음

주의: persona 데이터는 인물 배경용입니다. 금융 데이터는 합성 이벤트입니다. 제안서에는 **공개 persona 데이터 기반 가상 가족 생성 + 합성 금융 이벤트 기반 Agent 시연**으로 표현합니다.

## 폴더 구조

```text
jb-finai-family-care-agent-be/
  src/
    app/       # CLI/FastAPI 실행 진입점
    api/       # routes, schemas, demo server
    agents/    # agent orchestration
    core/      # config, policy, LLM client, data store, trace
    tools/     # 금융 계산/분석 도구
  data/
    demo_data.json
    personas/
  tests/
  runtime/

jb-finai-family-care-agent-fe/
  src/
    App.jsx
    main.jsx
    styles.css
  vite.config.js

paper/         # 조사, 제출 전략, 보고서 초안
scripts/       # 데이터 수집 및 제출 문서 생성 스크립트
data/          # 대회 원본 자료와 외부 수집 원본
```

## 현재 상태

- FastAPI 백엔드 구현 완료
- React 프론트엔드 폴더 구성 완료
- 로컬 Gemma/vLLM 호환 endpoint 연동
- Gemma Planner/Reasoner Agent 구현
- Agent orchestration trace 구현
- MemorySecurityGate와 ConsentPrivacyGate 구현
- BankAdvisorHandoffAgent 구현
- 페르소나별 unittest 추가

## 한계

이 MVP는 세무·투자 결정을 확정 제공하지 않습니다. 상속세, 증여세, 투자상품 추천은 상담 준비 리스크와 확인 필요성만 안내합니다. 실제 서비스에서는 금융회사 내부 정책, 상담원 승인, 전문가 연결, 마이데이터 연동이 필요합니다.
