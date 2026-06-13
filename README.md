# JB Fin:AI Family Care Agent

Team: `orqan137`

![Family Care Agent service screen](docs/assets/service-launch-hero.png)

JB금융그룹 Fin:AI Challenge 지정주제 1, **LifeLong WM AI Agent**를 가족 금융 케어로 확장한 Agent MVP입니다.

`우리 가족 안심금융 Agent`는 한 사람의 자산관리에서 멈추지 않습니다. 고령 부모의 금융사기와 의료비, 40대 관리자의 은퇴·부양 부담, 성인 자녀의 소비 프라이버시, 10대 자녀의 금융교육을 하나의 가족 WM 흐름으로 연결합니다. 다만 가족이라도 모든 정보를 공유하지 않습니다. Agent는 필요한 위험 신호만 동의 범위 안에서 전달하고, 상세 자산·거래·상담 원문은 개인의 것으로 남깁니다.

> 가족 금융 리스크를 함께 돌보되, 민감정보는 끝까지 개인의 것으로 남기는 Family LifeLong WM Agent.

## 한눈에 보는 MVP

- **LLM이 두뇌 역할을 합니다.** `LLMPlannerAgent`가 요청자, 질의, 가족 이벤트, 장기기억을 읽고 실행할 agent를 선택합니다.
- **도메인 agent가 실제 업무를 나눠 맡습니다.** 자산/연금/부동산, 이상거래, 건강/보험, 부양·은퇴, 상속/증여, 상담 연결, 자녀 코칭을 7개 agent로 분리했습니다.
- **가족 프라이버시는 gate가 지킵니다.** 성인 자녀 소비내역, 상담 이력, 부모 거래 상세는 요청자와 동의 scope에 따라 마스킹되거나 차단됩니다.
- **장기기억은 비식별 절차로만 남깁니다.** 반복 이상거래 패턴은 playbook으로 누적되고, 3회 이상 검증되면 `SKILL.md`로 승격됩니다.
- **시연 증거가 JSON으로 남습니다.** 10개 페르소나 시나리오가 실행 agent, skip agent, privacy block, final response를 trace로 기록합니다.

![JB Family Fin Care Agent overview](docs/assets/family-care-overview.svg)

이미지 중심 소개 페이지: [docs/intro.html](docs/intro.html)

## 왜 가족 금융 케어인가

중년 가족 관리자는 보통 세 가지를 동시에 떠안습니다.

- 부모님의 금융사기, 의료비, 상속/증여 준비
- 본인의 대출, 은퇴 저축, 부양 부담
- 자녀의 소비 습관, 금융교육, 독립 준비

문제는 이 셋이 서로 연결되어 있으면서도, 공개되어서는 안 되는 정보가 많다는 점입니다. 부모님의 계좌 상세, 성인 자녀의 소비내역, 상담 원문은 가족이라도 함부로 볼 수 없습니다.

그래서 이 서비스는 기능을 많이 붙인 챗봇이 아니라, **Agent가 판단하고 Gate가 지키는 가족 금융 케어 구조**로 동작합니다.

## 4대 원칙

1. **Agent-first**: 모든 주요 기능은 Agent 실행 단위로 분리하고 trace를 남깁니다.
2. **Privacy-first**: 가족이라도 상세 자산, 거래, 상담 원문은 기본 비공개입니다.
3. **LLM-as-brain**: LLM이 실행할 agent 선택, 위험 해석, 최종 응답, 장기기억 작성을 판단합니다 (현재 Gemma 연결, 교체 가능).
4. **Tool/Gate 검증**: 계산, 권한 판정, 마스킹은 코드와 tool이 검증하고 제한합니다.

## 핵심 흐름

![Agent decision pipeline](docs/assets/agent-pipeline.svg)

요청자 맥락과 자연어 질의는 LLMPlannerAgent가 먼저 읽습니다. **Planner가 선택한 `priority_agents`가 그대로 실제 실행 목록이 됩니다.** 질의가 특정 주제(예: "부모님 계좌 이상거래만 확인해줘")면 필요한 agent만 실행하고, 나머지는 trace에 `skip_agent_by_llm_plan`으로 기록합니다. 질의가 없는 정기 점검이거나 LLM이 불가한 경우에는 전체 agent를 planner 우선순위 순으로 실행해 데모가 항상 동작합니다.

이후 Memory Gate가 장기기억 노출 범위를 가르고, 금융 tool이 이상거래·보험·은퇴·상속 준비 관찰값을 만든 뒤, LLMRiskReasoningAgent가 위험 해석과 다음 행동을 결정합니다. `ConsentPrivacyGate`, `MemorySecurityGate`, `ReflectionAgent`는 planner가 생략할 수 없는 고정 단계입니다. LLMResponderAgent는 gate를 통과한 결과만 읽고 질의에 대한 최종 응답을 합성합니다.

API는 `POST /agent/run`에 `{"requester_id": "...", "query": "..."}`를 받습니다. `query`가 비어 있으면 전체 정기 점검입니다.

**패턴 학습(케어 플레이북)**: 처리한 이상거래는 `PlaybookDistillAgent`가 비식별 패턴(예: `transfer|new_recipient|sms_link_origin|high_amount|mobile`)으로 `runtime/playbooks.json`에 누적합니다. 같은 수법이 재발하면 위험 점수에 결정적 가중치(+0.05/회, 상한 +0.15)가 붙고, planner에 사전지식으로 주입되어 실행할수록 대응이 좋아집니다. 금액·수취인·메모 원문은 저장하지 않으며 테스트로 강제합니다. 학습된 패턴은 `GET /memory/playbooks`로 확인합니다. 설계 근거: `paper/playbook_memory_design.md` (Voyager skill library, Reflexion, ExpeL, CBR).

**스킬 승격(Hermes 방식)**: 같은 패턴이 3회 이상 검증되면 LLM이 `runtime/knowledge/skills/<패턴>/SKILL.md`(frontmatter + 절차/주의)로 승격하고, ReflectionAgent의 운영 원칙은 `runtime/knowledge/MEMORY.md`에 중복 없이 누적됩니다. 승격된 스킬은 planner 컨텍스트(`known_skills`)로 주입되며 `GET /memory/skills`로 확인합니다.

## 에이전트

| Agent | 판단 | 사용하는 데이터/tool | 출력 |
| --- | --- | --- | --- |
| `FamilyOrchestrator` | 이번 요청에서 어떤 Agent를 실행할지 계획 | requester, family profile | execution plan |
| `LifeStageRouter` | 고령 부모/중년 관리자/자녀별 경로 분기 | life_stage, intervention_style | lifecycle routes |
| `LLMPlannerAgent` | 질의·요청자 맥락을 보고 실행할 agent와 우선순위 선택 | query, family, events, memory tags | LLM execution focus |
| `MemorySecurityGate` | 장기 메모리를 분석용과 응답 노출용으로 분리 | memories, consents | memory disclosure report |
| `FamilyWMInsightAgent` | 가족 전체 WM 리스크 요약 | assets, pension, debt | family WM overview |
| `ParentSafetyAgent` | 고령 부모 이상거래 탐지 | transactions, fraud tool | guardian alert |
| `LLMRiskReasoningAgent` | tool 관찰값을 읽고 위험도, 알림 대상, 다음 행동 판단 | fraud score, policy, redacted tx | LLM risk reasoning |
| `LLMResponderAgent` | gate 통과 결과만 읽고 질의에 대한 최종 응답 합성 | query, gated answers | agent_reply |
| `PlaybookDistillAgent` | 반복 이상거래/공격 패턴을 비식별 특징으로 누적 학습 | tx features, risk reasons | fraud pattern playbook |
| `HealthInsuranceRiskAgent` | 건강/보험 공백을 재무 리스크로 연결 | health, insurance | risk summary |
| `ManagerWMImpactAgent` | 부모 부양이 은퇴 준비에 미치는 영향 판단 | medical spend, retirement tool | saving impact band |
| `EstateTaxReadinessAgent` | 상속/증여 준비 리스크 점검 | estate data, documents | consultation checklist |
| `BankAdvisorHandoffAgent` | 전담 은행원과 상담 이력 연결 | advisors, consultations, consents | next 상담 행동 |
| `ChildFinanceCoachAgent` | 미성년 자녀 용돈 코칭 | allowance transaction | education mission |
| `ConsentPrivacyGate` | 가족 간 정보 공개 범위 판정 | consent policy | redacted output |
| `ReflectionAgent` | 다음 상담에 쓸 기억 저장 | trace | reflection memory |

## 대회 요구사항 충족

| 대회 요구/예시 기능 | 구현 | 시연 포인트 |
| --- | --- | --- |
| AI가 상황과 데이터를 이해하고 판단·행동하는 Agent형 서비스 | `LLMPlannerAgent`, `FamilyOrchestrator`, `trace` | 자연어 질의별 실행 agent가 달라짐 |
| 자산, 연금, 부동산 통합 분석 | `FamilyWMInsightAgent` | 가족 전체 WM 요약 |
| 개인별 재무 상황에 맞는 인사이트 | `LifeStageRouter`, `ManagerWMImpactAgent`, `ChildFinanceCoachAgent` | 관리자·부모·성인 자녀·미성년 자녀별 응답 분기 |
| 이상거래 탐지 및 가족/보호자 알림 | `ParentSafetyAgent`, `LLMRiskReasoningAgent`, `ConsentPrivacyGate` | 보호자에게는 `고액`으로 마스킹, 본인에게는 상세 공개 |
| 건강, 보험 등 이종 데이터 연계 | `HealthInsuranceRiskAgent` | 의료비 증가와 보험 보장 공백을 재무 리스크로 요약 |
| 사용자 특성별 대화/안내 방식 조정 | persona별 `intervention_style`, `LLMResponderAgent` | 고령 부모는 짧고 쉬운 안내, 10대는 미션형 코칭 |
| 장기기억 기반 개선 | `PlaybookDistillAgent`, `ReflectionAgent`, `SKILL.md` | 반복 패턴이 playbook으로 강화되고 planner에 재주입 |

추가 차별점으로 전담 은행원 handoff, 상담 이력 보호, 장기 메모리 보안, 상속/증여 준비 triage를 넣었습니다.

## 페르소나

페르소나는 네 명의 가족 구성원으로 구성합니다. 같은 가족 안에서 공개 범위가 갈리는 상황을 깊게 보여줍니다.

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

## LLM 연결 (모델 중립)

LLM 설정은 `.env`의 `LLM_*` 값으로만 제어합니다. OpenAI 호환 chat/completions 서버면 무엇이든 교체 가능합니다 (DeepSeek, Qwen, GPT 등). 과거 `GEMMA_*` 변수도 fallback으로 계속 인식됩니다.

```text
LLM_BASE_URL=http://113.198.66.78:13127/v1   # 대회 Gemma 서버 (교체 가능)
LLM_MODEL=google/gemma-4-E2B-it
LLM_API_KEY=                                  # 키가 필요한 서버만 입력
```

LLM은 `LLMPlannerAgent`(실행할 agent 선택), `LLMRiskReasoningAgent`(위험 해석), `LLMResponderAgent`(질의에 대한 최종 응답 합성), `ReflectionAgent`(장기기억 작성)에서 판단을 수행합니다. 네트워크나 모델 오류가 있어도 fallback 판단으로 trace 구조와 데모는 유지됩니다.

LLM 경로 검증:

```powershell
cd jb-finai-family-care-agent-be
python scripts_check_llm_path.py
```

## Agent 판단 파이프라인

```mermaid
sequenceDiagram
    participant User as 요청자
    participant Planner as LLMPlannerAgent
    participant Memory as MemorySecurityGate
    participant Tools as Financial Tools
    participant Reasoner as LLMRiskReasoningAgent
    participant Gate as ConsentPrivacyGate
    participant Responder as LLMResponderAgent
    participant Output as Response

    User->>Planner: 가족 구성원과 이벤트 맥락
    Planner->>Memory: 우선순위와 커뮤니케이션 전략
    Memory->>Tools: 노출 가능한 기억과 분석용 기억 분리
    Tools->>Reasoner: 이상거래 점수, 보험/은퇴/상속 관찰값
    Reasoner->>Gate: 위험 해석과 다음 행동
    Gate->>Responder: 동의 범위 내 마스킹 결과
    Responder->>Output: 최종 응답, trace, reflection
```

## API

```text
GET  /health
POST /agent/run
GET  /persona/summary
GET  /memory/reflections
GET  /memory/playbooks
GET  /memory/skills
```

요청 예시:

```json
{
  "requester_id": "admin_01",
  "query": "부모님 계좌 이상거래만 확인해줘"
}
```

응답에는 `answer`, `decision_summary`, `artifacts`, `trace`가 함께 들어갑니다. 심사와 시연에서는 `trace`를 열어 Agent가 어떤 판단을 했는지 보여주면 됩니다.

## 테스트

```powershell
cd jb-finai-family-care-agent-be
python -m unittest discover -s tests -v
python scripts_check_llm_path.py
python scripts_run_scenarios.py --mock-llm
python scripts_run_scenarios.py --json-dir runtime/scenario_runs/real-latest
```

테스트하는 것:

- 가족 관리자는 부모 이상거래 알림을 받지만 금액/수취인은 마스킹됩니다.
- 고령 부모 본인은 자기 의심거래 상세를 볼 수 있습니다.
- 성인 자녀의 소비내역과 상담 이력은 부모에게 비공개입니다.
- 미성년 자녀는 본인 용돈 코칭을 받고, 보호자는 요약만 봅니다.
- 자연어 질의가 있을 때 LLM planner가 실행 agent를 선택하고, 제외 agent를 trace에 남깁니다.
- 반복 이상거래 패턴은 비식별 playbook으로 누적되고, 3회 이상 검증되면 `SKILL.md`로 승격됩니다.

시나리오 실행 결과는 JSON trace로 저장됩니다. 시연영상에서는 이 파일을 열어 `executed_agents`, `skipped_agents`, `privacy_blocks`, `agent_reply`, `steps`를 보여주면 됩니다.

- `runtime/scenario_runs/latest/index.json`: mock LLM 재현용 요약
- `runtime/scenario_runs/latest/S*.json`: mock LLM 시나리오별 trace
- `runtime/scenario_runs/real-latest/index.json`: 실제 Gemma 경로 요약
- `runtime/scenario_runs/real-latest/S*.json`: 실제 Gemma 시나리오별 trace

최신 확인 결과:

| 경로 | 결과 |
| --- | --- |
| mock LLM | 10 scenarios, PASS 34 / FAIL 0 |
| real Gemma LLM | 10 scenarios, PASS 34 / FAIL 0 |

대회 요구사항 충족 여부는 [docs/COMPETITION_REQUIREMENTS_CHECK.md](docs/COMPETITION_REQUIREMENTS_CHECK.md)에, 시나리오별 기대 결과는 [docs/DEMO_SCENARIOS.md](docs/DEMO_SCENARIOS.md)에 정리되어 있습니다.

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
    orchestrator.py   # 실행 루프: planner 선택 → agent 실행 → gate → respond → reflect
    agents/           # LLM 판단 agent (agent 1개 = 파일 1개)
      registry.py     #   planner가 선택 가능한 도메인 agent 목록 (추가 = 항목 1개)
      planner.py      #   [LLM] 실행할 agent·우선순위 선택
      risk_reasoner.py#   [LLM] 이상거래 위험 해석
      responder.py    #   [LLM] gate 통과 결과로 최종 응답 합성
      reflection.py   #   [LLM] 장기기억 기록
      domain/         # 업무 도메인 agent 7개
        parent_safety.py / family_insight.py / health_insurance.py
        manager_impact.py / estate_readiness.py / advisor_handoff.py / child_coach.py
    memory/           # 기억 관리 (CrewAI memory / Hermes plugins-memory 관례)
      store.py        #   에피소드 기억(reflection 저장·캡) + 개인 장기기억 회수
      playbook.py     #   절차 기억: 반복 이상거래 패턴 학습
      skills.py       #   Hermes식 SKILL.md/MEMORY.md — 3회+ 검증 패턴을 스킬로 승격
    gates/            # planner가 생략할 수 없는 고정 gate
      consent_gate.py / memory_gate.py
    tools/            # 순수 계산 함수 (fraud_score 등) — LLM 없음
    core/             # config, LLM client, policy, data store(IO), trace
    api/              # routes, schemas, demo server
    app/              # CLI/FastAPI 실행 진입점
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
docs/          # 이미지 중심 소개 페이지와 서비스 다이어그램
```

## 현재 상태

- FastAPI 백엔드 구현 완료
- React 프론트엔드 폴더 구성 완료
- OpenAI 호환 LLM endpoint 연동 (현재 Gemma, 교체 가능)
- LLM Planner/Reasoner/Responder Agent 구현
- Agent orchestration trace 구현
- MemorySecurityGate와 ConsentPrivacyGate 구현
- BankAdvisorHandoffAgent 구현
- PlaybookDistillAgent, SKILL.md 승격, MEMORY.md 누적 구현
- 페르소나/플레이북/스킬 unittest 추가
- 실 LLM 경로 검증 스크립트와 시연 시나리오 자동 실행 스크립트 추가

## 한계

서비스는 세무·투자 결정을 확정 제공하지 않습니다. 상속세, 증여세, 투자상품 추천은 상담 준비 리스크와 확인 필요성만 안내합니다. 실제 운영에서는 금융회사 내부 정책, 상담원 승인, 전문가 연결, 마이데이터 연동이 필요합니다.
