# JB Fin:AI Family Care Agent

Team: `orqan137`

<p align="center">
  <img src="docs/assets/report-service-scope.png" alt="우리 가족 안심금융 Agent 기능 범위 리포트 도표" width="920">
</p>

# 우리 가족 안심금융 Agent

JB금융그룹 Fin:AI Challenge 지정주제 1 **LifeLong WM(Wealth Management) AI Agent**를 가족 단위 금융 케어로 확장한 MVP입니다.

고령 부모의 이상거래, 40대 가족 관리자의 부양·은퇴 부담, 성인 자녀의 소비 프라이버시, 10대 자녀의 금융교육을 하나의 흐름으로 다룹니다. 가족 리스크는 함께 보되, 상세 자산·거래·상담 이력은 동의 범위 안에서만 공유합니다.

> 가족에게 다 말하지 않아도, 위험은 혼자 떠안지 않게.

## MVP 요약

<p align="center">
  <img src="docs/assets/report-agent-pipeline.png" alt="우리 가족 안심금융 Agent 처리 파이프라인 리포트 도표" width="920">
</p>

| 핵심 | 구현 |
| --- | --- |
| Agent 판단 | `LLMPlannerAgent`가 요청자·질의·가족 이벤트·기억을 읽고 실행할 agent를 고릅니다. |
| 가족 금융 케어 | 자산/연금/부동산, 이상거래, 건강/보험, 부양·은퇴, 상속/증여 준비, 상담 연결, 자녀 코칭을 다룹니다. |
| 프라이버시 | `ConsentPrivacyGate`가 가족 간 공개 범위를 판정하고 금액·수취인·상담 이력을 마스킹합니다. |
| 장기기억 | 반복 이상거래 패턴은 비식별 playbook으로 쌓이고, 3회 이상 검증되면 `SKILL.md`로 승격됩니다. |
| 시연 증거 | 10개 페르소나 시나리오가 실행/제외 agent, privacy block, 최종 응답을 JSON trace로 남깁니다. |

## 왜 가족 금융 케어인가

개인 WM은 자산 증식 중심으로 설계되기 쉽습니다. 실제 가족의 금융 불안은 조금 다릅니다.

- 고령 부모는 금융사기, 의료비 증가, 디지털 금융 장벽에 취약합니다.
- 40~50대 자녀는 부모 부양, 본인 은퇴, 자녀 교육비를 동시에 관리합니다.
- 성인 자녀는 가족의 지원을 받을 수 있지만 소비·상담 이력은 별도로 보호받아야 합니다.
- 미성년 자녀는 상세 금융 분석보다 안전한 용돈 코칭과 금융 습관 형성이 중요합니다.

이 서비스는 가족을 하나의 계정으로 묶지 않습니다. 요청자와 동의 범위에 따라 같은 데이터도 다르게 보입니다.

할아버지가 보이스피싱 실수를 아들에게 말하기 부끄럽거나, 손자가 월세·군적금·투자 문제를 부모에게 바로 알리기 어려운 순간에도 agent는 먼저 위험을 감지합니다. 상세 내역은 숨겨 둔 채 본인에게 해결 경로를 제안하고, 필요하면 전담 은행원 상담으로 연결합니다.

## 4대 원칙

1. **LLM as Brain** — LLM이 실행할 agent, 위험 해석, 최종 응답, 장기기억 작성을 판단합니다.
2. **Gate as Guard** — 개인정보 공개, 마스킹, 장기기억 노출은 코드 gate가 검증합니다.
3. **Trace as Evidence** — 모든 실행은 `decision_summary`, `artifacts`, `trace`로 남습니다.
4. **Memory as Playbook** — 반복 위험은 원문이 아니라 비식별 대응 절차로 축적됩니다.

## Agent Pipeline

<p align="center">
  <img src="docs/assets/report-agent-pipeline.png" alt="Agent Pipeline: LLM planner, domain agents, privacy gate, long-term memory, JSON trace" width="920">
</p>

```text
사용자 질의
  → LLMPlannerAgent        실행할 domain agent 선택
  → MemorySecurityGate     기억을 분석용/노출용으로 분리
  → Domain Agents          가족 WM, 이상거래, 건강/보험, 은퇴 영향, 상속 준비, 상담 연결, 20대 생애전환, 용돈 코칭
  → Tools                  fraud score, retirement impact, disclosure policy 계산
  → ConsentPrivacyGate     동의 범위 판정과 마스킹
  → LLMResponderAgent      gate를 통과한 정보만으로 최종 응답 생성
  → Playbook/Reflection    비식별 패턴과 운영 원칙 저장
  → JSON Trace             시연·검증용 증거 기록
```

## 에이전트 구성

| Agent | 역할 |
| --- | --- |
| `LLMPlannerAgent` | 자연어 질의와 가족 맥락을 보고 실행할 agent를 선택합니다. |
| `FamilyWMInsightAgent` | 자산·연금·부동산·부채를 가족 WM 관점으로 요약합니다. |
| `ParentSafetyAgent` | 고령 부모의 이상거래 신호를 찾고 보호자 알림 가능성을 판단합니다. |
| `HealthInsuranceRiskAgent` | 건강·보험 데이터를 재무 리스크와 연결합니다. |
| `ManagerWMImpactAgent` | 부모 부양비가 관리자 은퇴 준비에 주는 영향을 계산합니다. |
| `EstateTaxReadinessAgent` | 상속·증여 확정 계산이 아니라 준비 리스크와 상담 필요성을 점검합니다. |
| `BankAdvisorHandoffAgent` | 가족 구성원별 전담 은행원과 상담 이력을 연결합니다. |
| `YoungAdultLifecycleAgent` | 20대 성인 자녀의 월세·공과금·아르바이트·군적금·전역 목돈을 점검합니다. |
| `ChildFinanceCoachAgent` | 10대 자녀에게 용돈 사용을 미션형으로 코칭합니다. |
| `ConsentPrivacyGate` | 가족 간 상세 정보 공개 여부와 마스킹을 결정합니다. |
| `Playbook memory distillation` | 반복 이상거래 패턴을 비식별 playbook으로 누적하는 장기기억 단계입니다. |
| `ReflectionAgent` | 다음 실행에 쓸 운영 원칙을 `MEMORY.md`에 정리합니다. |

## 대회 요구사항 매핑

| 요구/예시 기능 | 구현 |
| --- | --- |
| AI가 상황과 데이터를 이해하고 판단·행동하는 Agent형 서비스 | LLM planner + domain agents + fixed gates + trace |
| 자산·연금·부동산·소비 흐름 통합 분석 | `FamilyWMInsightAgent`, `ManagerWMImpactAgent` |
| 이상거래 탐지와 가족/보호자 알림 | `ParentSafetyAgent`, `LLMRiskReasoningAgent`, `ConsentPrivacyGate` |
| 건강·보험 등 이종 데이터 연계 | `HealthInsuranceRiskAgent` |
| 사용자 특성별 대화·안내 방식 조정 | persona별 `intervention_style`, `LLMResponderAgent` |
| 고령자 친화 안내 | 고령 부모 persona, 짧은 응답, 본인 scope 상세 확인 |
| 활용 시나리오 구체화 | 10개 페르소나 시나리오와 JSON evidence |

요구사항 점검표는 [docs/COMPETITION_REQUIREMENTS_CHECK.md](docs/COMPETITION_REQUIREMENTS_CHECK.md)에 정리했습니다.

## 빠른 실행

백엔드:

```powershell
cd jb-finai-family-care-agent-be
python -m pip install -r requirements.txt
python -m src.app.main --web --port 8000
```

프론트엔드:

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

## LLM 연결

OpenAI 호환 `chat/completions` 서버를 사용합니다. `.env`의 `LLM_*` 값만 바꾸면 Gemma, DeepSeek, Qwen, GPT 계열 서버로 교체할 수 있습니다.

```text
LLM_BASE_URL=http://113.198.66.78:13127/v1
LLM_MODEL=google/gemma-4-E2B-it
LLM_API_KEY=
```

LLM은 네 지점에서 쓰입니다.

| 위치 | 판단 |
| --- | --- |
| `LLMPlannerAgent` | 실행할 agent 선택 |
| `LLMRiskReasoningAgent` | 이상거래 관찰값 해석 |
| `LLMResponderAgent` | gate 통과 결과 기반 최종 응답 |
| `ReflectionAgent` | 장기기억 작성 |

모델이나 네트워크가 불안정해도 fallback 판단으로 카드와 trace 구조는 유지됩니다.

## API

```text
GET  /health
POST /agent/run
POST /api/run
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

`query`가 비어 있으면 전체 정기 점검으로 실행합니다. 응답에는 `answer`, `decision_summary`, `artifacts`, `trace`가 함께 들어갑니다.

## 검증

```powershell
cd jb-finai-family-care-agent-be
python -m unittest discover -s tests -v
python scripts_check_llm_path.py
python scripts_run_scenarios.py --mock-llm
python scripts_run_scenarios.py --json-dir runtime/scenario_runs/real-latest
```

최신 확인 결과:

| 경로 | 결과 |
| --- | --- |
| mock LLM | 10 scenarios, PASS 38 / FAIL 0 |
| real Gemma LLM | 10 scenarios, PASS 38 / FAIL 0 |
| LLM path quick check | LLM planner 제어 PASS |

시나리오별 기대 결과는 [docs/DEMO_SCENARIOS.md](docs/DEMO_SCENARIOS.md)에 있습니다. 보고서/PPT에 바로 옮길 파이프라인과 장면 구성은 [docs/DEMO_REPORT_READY_SCENARIOS.md](docs/DEMO_REPORT_READY_SCENARIOS.md)에 정리했습니다. 실행 JSON은 `runtime/scenario_runs/` 아래에 생성되며 Git에는 올리지 않습니다.

## 데이터

대회에서 별도 금융 데이터는 제공되지 않았습니다. MVP는 다음 데이터로 시연합니다.

- 공개 persona seed: NVIDIA Nemotron-Personas-Korea 기반 가상 인물 seed
- 공개 금융 통계 앵커: 가계금융복지조사, 가계동향조사, 고령자 통계, 청년 실태조사, 보이스피싱 공개자료, 기준금리
- 합성 금융 이벤트: 공개 지표의 금액대와 위험 신호를 반영한 가족 구성원, 거래, 자산, 보험, 건강, 상담 이력
- 실제 개인정보 없음

persona 데이터는 인물 배경용입니다. 금융 판단과 시연은 공개 통계로 보정한 합성 이벤트로만 수행합니다. 합성 기준은 [docs/DATA_SYNTHESIS.md](docs/DATA_SYNTHESIS.md)에 정리했습니다.

## 구조

```text
jb-finai-family-care-agent-be/   FastAPI, agents, gates, tools, memory, tests
jb-finai-family-care-agent-fe/   React/Vite demo UI
docs/                            소개 이미지, 요구사항 점검, 시나리오
data/                            대회 자료와 외부 수집 원본
paper/                           agent/memory 조사와 설계 근거
```

세부 백엔드 구조는 [jb-finai-family-care-agent-be/README.md](jb-finai-family-care-agent-be/README.md), 프론트 구조는 [jb-finai-family-care-agent-fe/README.md](jb-finai-family-care-agent-fe/README.md)를 참고하세요.

## 한계

이 MVP는 세무·투자 결정을 확정 제공하지 않습니다. 상속세, 증여세, 투자상품 추천은 준비 리스크와 상담 필요성만 안내합니다. 실제 운영에는 금융회사 내부 정책, 상담원 승인, 알림 채널, 마이데이터 연동이 필요합니다.
