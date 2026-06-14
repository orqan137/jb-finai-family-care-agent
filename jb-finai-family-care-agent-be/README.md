# 우리 가족 안심금융 Agent Backend

가족 금융 케어 Agent의 FastAPI 백엔드입니다. 자연어 질의와 요청자 ID를 받아 LLM planner가 실행할 agent를 고르고, 금융 tool과 privacy gate가 계산·마스킹·검증을 맡습니다. 최종 응답은 gate를 통과한 결과만 읽은 LLMResponderAgent가 생성합니다.

## 핵심 기능

- `LLMPlannerAgent`: 질의, 요청자, 가족 이벤트, 장기기억을 보고 실행할 agent와 우선순위를 선택
- `FamilyOrchestrator`: planner가 고른 agent만 선택 순서대로 실행하고, 제외 agent는 trace에 기록
- `MemorySecurityGate`: 장기기억을 분석용과 응답 노출용으로 분리
- 도메인 agent 8개: 통합 WM, 부모 이상거래, 건강/보험, 부양·은퇴 영향, 상속/증여 준비, 은행원 handoff, 20대 생애전환, 10대 용돈 코칭
- `LLMRiskReasoningAgent`: 이상거래 tool 관찰값과 동의 범위를 근거로 위험 해석과 다음 행동 판단
- `ConsentPrivacyGate`: 가족 간 상세 자산·거래·상담 이력 공개 범위 판정
- `Playbook memory distillation`: 반복 이상거래 패턴을 비식별 playbook으로 누적하고 재발 시 위험 가중
- `ReflectionAgent`: 실행 교훈을 reflection memory와 `MEMORY.md`로 누적
- `SKILL.md` 승격: 같은 비식별 패턴이 3회 이상 검증되면 대응 절차를 `runtime/knowledge/skills/`에 저장

## 구조

```text
jb-finai-family-care-agent-be/
  src/
    orchestrator.py      # 실행 루프: plan -> run agents -> gate -> respond -> reflect
    agents/
      registry.py        # planner가 선택 가능한 도메인 agent 목록
      planner.py         # LLM 실행 계획
      risk_reasoner.py   # LLM 위험 해석
      responder.py       # LLM 최종 응답
      reflection.py      # LLM 장기기억 작성
      domain/            # 업무 agent 8개
    gates/
      consent_gate.py
      memory_gate.py
    memory/
      store.py           # reflection memory
      playbook.py        # 반복 이상거래 절차 기억
      skills.py          # SKILL.md / MEMORY.md 관리
    tools/
      financial_tools.py # LLM 없는 계산 함수
    core/
      config.py
      data_store.py
      llm_client.py
      policy.py
      trace.py
    api/
      routes.py
      schemas.py
      server.py
    app/
      main.py
      cli.py
  data/
    demo_data.json
    personas/
  runtime/
    .gitkeep
```

루트 `data/`는 대회 원본 자료와 외부 수집 원본입니다. 백엔드 실행 데이터는 `jb-finai-family-care-agent-be/data/`에 둡니다. `runtime/*.json`과 `runtime/knowledge/`는 실행 중 생성되는 기억 파일이라 Git에 올리지 않습니다.

## 설치

```powershell
python -m pip install -r requirements.txt
```

또는 Codex 번들 Python을 사용할 수 있습니다.

```powershell
& 'C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pip install -r requirements.txt
```

## 실행

CLI:

```powershell
python -m src.app.main
```

FastAPI 서버:

```powershell
python -m src.app.main --web --port 8000
```

또는:

```powershell
python -m uvicorn src.app.main:app --host 127.0.0.1 --port 8000
```

## URL

```text
Demo UI:       http://127.0.0.1:8000
Swagger Docs:  http://127.0.0.1:8000/docs
OpenAPI JSON:  http://127.0.0.1:8000/openapi.json
```

## API

```text
GET  /health
POST /agent/run
POST /api/run              # 하위호환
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

`query`가 비어 있으면 전체 정기 점검으로 실행합니다. `query`가 있으면 LLMPlannerAgent가 관련 agent만 선택하고, 제외된 agent는 trace와 카드 응답에 표시합니다.

## LLM 연결

OpenAI 호환 `chat/completions` 서버를 사용합니다. 현재 기본값은 대회용 Gemma 서버이며, DeepSeek, Qwen, GPT 계열 서버로 교체할 때는 `.env`의 `LLM_*` 값만 바꾸면 됩니다. 기존 `GEMMA_*` 변수도 fallback으로 인식합니다.

```text
LLM_BASE_URL=http://113.198.66.78:13127/v1
LLM_MODEL=google/gemma-4-E2B-it
LLM_API_KEY=
```

LLM은 네 위치에서 판단합니다.

- `LLMPlannerAgent`: 실행할 agent 선택
- `LLMRiskReasoningAgent`: 이상거래 관찰값 해석
- `LLMResponderAgent`: gate 통과 결과 기반 최종 응답
- `ReflectionAgent`: 다음 실행에 쓸 운영 원칙 작성

서버나 모델 응답이 불안정해도 fallback 판단으로 카드와 trace 구조는 유지됩니다.

## 검증

전체 테스트:

```powershell
python -m unittest discover -s tests -v
```

LLM 경로 검증:

```powershell
python scripts_check_llm_path.py
```

페르소나 시나리오:

```powershell
python scripts_run_scenarios.py --mock-llm
python scripts_demo_live.py
```

`scripts_demo_live.py`는 실 LLM 환경에서 시나리오를 실행하고 `runtime/demo_live_report.md`를 생성합니다.

## 대회 요구사항 매핑

| 대회 예시 | 구현 |
| --- | --- |
| 자산, 연금, 부동산 통합 분석 | `FamilyWMInsightAgent` |
| 이상거래 탐지 및 가족/보호자 알림 | `ParentSafetyAgent` + `LLMRiskReasoningAgent` + `ConsentPrivacyGate` |
| 건강, 보험 등 이종 데이터 연계 | `HealthInsuranceRiskAgent` |
| 사용자 특성별 적응형 안내 | 생애주기별 `intervention_style` + `LLMResponderAgent` |
| 상담/영업점 연결 | `BankAdvisorHandoffAgent` |
| 20대 생애전환 금융 케어 | `YoungAdultLifecycleAgent` |
| 장기 메모리 | reflection memory, playbook memory, `MEMORY.md`, `SKILL.md` |
| Agent orchestration | `orchestrator.py`, `AGENT_REGISTRY`, `trace`, `artifacts` |

## 응답과 trace

`POST /agent/run` 응답에는 다음 정보가 함께 들어갑니다.

- `answer`: 화면 카드와 최종 응답
- `decision_summary`: 긴급 알림, 실행/제외 agent, LLM source, privacy block
- `artifacts`: agent별 상세 결과
- `trace`: plan, route, retrieve, reason, guard, respond, reflect 단계의 실행 로그

시연에서는 `decision_summary.execution`과 `trace`를 열어 LLM planner가 실제 실행을 제어하고 있음을 보여주면 됩니다.
