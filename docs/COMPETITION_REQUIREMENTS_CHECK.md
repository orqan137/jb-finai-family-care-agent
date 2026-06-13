# JB Fin:AI Challenge 요구사항 점검

검토일: 2026-06-13

## 확인 근거

- 공식/로컬 상세 주제 안내: `data/competition/downloads/[데이콘] JB금융그룹 Fin AI Challenge 상세주제 안내.pdf`
- 로컬 제출 양식: `data/competition/downloads/[데이콘] JB금융그룹 Fin AI Challenge MVP제안서 양식.pptx`, `data/competition/downloads/[데이콘] JB금융그룹 Fin AI Challenge 기능명세서 양식.docx`
- 구현 근거: `docs/ARCHITECTURE.md`, `docs/DEMO_SCENARIOS.md`, `jb-finai-family-care-agent-be/scripts_run_scenarios.py`

## 결론

현재 MVP는 지정주제 1 `LifeLong WM AI Agent 서비스 개발`의 핵심 요구를 충족한다.

서비스 범위는 개인 WM을 가족 단위 라이프케어로 확장하되, 가족 구성원별 동의 범위와 프라이버시를 agent/gate 구조로 분리한다. 대회 문서가 요구하는 Agent형 서비스, MVP 구현, 자산/연금/부동산/소비/건강/보험/사기 리스크 통합, 고령자 친화 안내, 활용 시나리오 구체화 요구에 모두 대응한다.

## 요구사항 매핑

| 대회 요구/방향 | 구현 | 검증 증거 | 상태 |
| --- | --- | --- | --- |
| AI가 상황과 데이터를 이해하고 판단·행동하는 Agent형 서비스 | `LLMPlannerAgent`가 실행 agent를 선택하고, domain agent/gate/responder가 단계별 실행 | `scripts_check_llm_path.py`, scenario JSON의 `planner_source`, `executed_agents`, `steps` | 충족 |
| 지정주제 1: LifeLong WM AI Agent | 가족 구성원 생애주기별 자산관리, 부양, 은퇴, 건강, 보험, 사기, 상담 연결 | `docs/ARCHITECTURE.md`, `docs/DEMO_SCENARIOS.md` | 충족 |
| 자산·연금·부동산·소비 흐름 통합 분석 | `FamilyWMInsightAgent`, `ManagerWMImpactAgent`, demo synthetic events | S1, S6 JSON trace | 충족 |
| 이상거래 탐지와 가족/보호자 알림 | `ParentSafetyAgent`, `LLMRiskReasoningAgent`, `ConsentPrivacyGate` | S1, S2, S7 JSON trace | 충족 |
| 건강·보험 등 이종 데이터와 생활·재무 리스크 연계 | `HealthInsuranceRiskAgent`, `ManagerWMImpactAgent` | S4, S6 JSON trace | 충족 |
| 사용자 특성별 대화·안내 조정 | persona, `intervention_style`, owner/guardian scope, LLM response | S3, S7, S8, S9 JSON trace | 충족 |
| 고령 고객의 디지털 장벽 완화 | 고령 부모 persona, 쉬운 문장/짧은 안내, 본인 scope 상세 확인 | S7 JSON trace | 충족 |
| 실제 활용 가능한 서비스 MVP | FastAPI backend, React frontend, demo data, scenario runner, JSON trace | README, backend README, scenario outputs | 충족 |
| MVP 제안서 제출 | `submission/drafts/MVP제안서_v3_우리_가족_안심금융_Agent.pptx` | v3 PPTX 생성 및 구조 확인 | 준비됨 |
| 기능명세서 제출 | `submission/drafts/기능명세서_v2_우리_가족_안심금융_Agent.docx` | 기존 산출물 존재 | 준비됨, 필요 시 v3 업데이트 권장 |
| 시연영상 | 제출 선택사항이지만 추천됨. JSON trace와 demo flow로 촬영 가능 | `runtime/scenario_runs/latest`, `runtime/scenario_runs/real-latest` | 촬영 준비됨 |

## JSON 검증 산출물

시나리오별 JSON은 실행할 때마다 아래 경로에 생성된다.

```bash
cd jb-finai-family-care-agent-be
python scripts_run_scenarios.py --mock-llm
python scripts_run_scenarios.py --json-dir runtime/scenario_runs/real-latest
```

생성 파일:

- `runtime/scenario_runs/latest/index.json`: mock LLM 재현용 전체 요약
- `runtime/scenario_runs/latest/S*.json`: mock LLM 시나리오별 trace
- `runtime/scenario_runs/real-latest/index.json`: 실제 Gemma 경로 전체 요약
- `runtime/scenario_runs/real-latest/S*.json`: 실제 Gemma 시나리오별 trace

각 JSON에는 다음 정보가 들어간다.

- `scenario`: 요청자, 질의, 시나리오 ID
- `checks`: PASS/FAIL 검증 항목
- `summary`: 실행 agent, 제외 agent, planner source, 최종 응답
- `steps`: agent trace를 시연용 단계로 정리한 목록
- `result`: 실제 orchestrator 전체 결과

## 최신 검증 결과

| 실행 모드 | 명령 | 결과 |
| --- | --- | --- |
| Mock LLM | `python scripts_run_scenarios.py --mock-llm` | 10 scenarios, PASS 34 / FAIL 0 |
| Real Gemma LLM | `python scripts_run_scenarios.py --json-dir runtime/scenario_runs/real-latest` | 10 scenarios, PASS 34 / FAIL 0 |
| LLM path quick check | `python scripts_check_llm_path.py` | 모델 연결, LLM planner 제어 PASS |

## 남은 리스크

- 기능명세서 v2는 이미 있으나, 이번에 추가한 10개 JSON trace와 팀명 `orqan137` 반영 기준으로 v3 업데이트가 필요하다.
- 실제 금융 API, 알림 발송, 상담 예약 시스템은 MVP 범위 밖이며 합성 데이터와 handoff 구조로 시연한다.
- 세금/상속은 확정 세액 계산이 아니라 준비 리스크 triage와 전문가 상담 연결로 표현해야 한다.
- 대회 마감 및 제출 포맷은 공식 DAKER 페이지에서 최종 제출 직전에 한 번 더 확인해야 한다.
