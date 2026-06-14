# JB Fin:AI Challenge 요구사항 점검

검토일: 2026-06-14

## 확인 근거

- 공식/로컬 상세 주제 안내: `data/competition/downloads/[데이콘] JB금융그룹 Fin AI Challenge 상세주제 안내.pdf`
- 로컬 제출 양식: `data/competition/downloads/[데이콘] JB금융그룹 Fin AI Challenge MVP제안서 양식.pptx`, `data/competition/downloads/[데이콘] JB금융그룹 Fin AI Challenge 기능명세서 양식.docx`
- 구현 근거: `docs/ARCHITECTURE.md`, `docs/DEMO_SCENARIOS.md`, `jb-finai-family-care-agent-be/scripts_run_scenarios.py`
- 최종 산출물: `submission/final/orqan137_우리_가족_안심금융_Agent_MVP제안서.pptx`, `submission/final/orqan137_우리_가족_안심금융_Agent_기능명세서.pdf`, `submission/final/orqan137_우리_가족_안심금융_Agent_기능명세서_report.docx`

## 결론

현재 MVP는 지정주제 1 `LifeLong WM AI Agent 서비스 개발`의 핵심 요구를 충족한다.

서비스 범위는 개인 WM을 가족 단위 라이프케어로 확장하되, 가족 구성원별 동의 범위와 프라이버시를 agent/gate 구조로 분리한다. 대회 문서가 요구하는 Agent형 서비스, MVP 구현, 자산/연금/부동산/소비/건강/보험/사기 리스크 통합, 고령자 친화 안내, 활용 시나리오 구체화 요구에 모두 대응한다.

## 평가항목별 제출 대응

| 평가항목 | 배점 | 우리 제출물 대응 | 상태 |
| --- | ---: | --- | --- |
| 1. 주제적합성 및 문제정의 | 20 | 지정주제 1 LifeLong WM을 가족 단위 금융 케어로 확장. 고령 부모, 40~50대 관리자, 20대/10대 자녀, 전담 은행원을 대상 사용자로 정의. Pain point는 “가족에게 다 말하기 어렵지만 위험은 해결되어야 함”으로 정리. | 충족 |
| 2. 금융업무·사업 연계성 및 고객가치 | 20 | 이상거래 탐지, 은퇴·부양 영향, 보험/건강 리스크, 상속·증여 준비, 전담 은행원 handoff를 JB금융 고객 여정에 연결. 개인정보·보안·내부통제 리스크는 privacy gate와 상담 연결 원칙으로 반영. | 충족, 계열사 연계 효과를 발표에서 더 강조 |
| 3. AI Agent 설계 및 기술적 구현 가능성 | 20 | `LLMPlannerAgent`가 판단하고 domain agents/tools/gates/responder가 행동·검증을 수행. Gemma LLM, FastAPI, React, JSON trace, synthetic data, rule tools, memory gate를 실제 코드로 구현. | 충족 |
| 4. MVP 완성도 및 검증 가능성 | 20 | 최종 PPTX/PDF/DOCX, README, 백엔드/프론트, 10개 시나리오 JSON trace, real Gemma PASS 38/38 검증 결과 보유. 시연영상은 아직 별도 촬영 필요. | 충족, 시연영상 제출 시 가점 가능 |
| 5. 혁신성·확장성 및 운영 리스크 관리 | 20 | 가족 통제형 자산관리 대신 privacy-preserving family WM agent로 차별화. 마이데이터, 카드, 보험, 연금, 상담 예약, 은행원 업무로 확장 가능. 환각·세무/투자 확정 조언·개인정보 노출은 gate/handoff/disclaimer로 관리. | 충족 |
| 시연영상 가점 | +5 | JSON trace 기반으로 S2 부모님 이상거래, S3 성인 자녀 소비 공개 차단, S8 월세·군적금 상담, S10 장기 메모리 시나리오 촬영 가능. | 미제출 시 5점 기회 손실 |

## AI Agent 공통 요건 매핑

| 공통 요건 | 대회 의미 | 우리 구현 |
| --- | --- | --- |
| 판단 | 입력, 상황, 데이터 등을 해석해 상태·위험·우선순위를 도출 | `LLMPlannerAgent`, `LLMRiskReasoningAgent`, domain agents가 요청자·대상자·동의 범위·위험 신호를 판단 |
| 행동 | 판단 결과에 따라 추가 질문, 근거 조회, 알림, 요약, 예약 등 다음 행동 선택 | `ParentSafetyAgent`, `BankAdvisorHandoffAgent`, `YoungAdultLifecycleAgent`, `EstateTaxReadinessAgent` 등이 상담 연결, 위험 요약, 코칭, 확인 요청 생성 |
| 검증/개선 | 결과 점검, 재시도, 종료 조건으로 품질 관리 | `ConsentPrivacyGate`, `MemorySecurityGate`, deterministic tools, scenario checks, JSON trace, playbook/reflection memory로 검증과 반복 개선 수행 |

## 요구사항 매핑

| 대회 요구/방향 | 구현 | 검증 증거 | 상태 |
| --- | --- | --- | --- |
| AI가 상황과 데이터를 이해하고 판단·행동하는 Agent형 서비스 | `LLMPlannerAgent`가 실행 agent를 선택하고, domain agent/gate/responder가 단계별 실행 | `scripts_check_llm_path.py`, scenario JSON의 `planner_source`, `executed_agents`, `steps` | 충족 |
| 지정주제 1: LifeLong WM AI Agent | 가족 구성원 생애주기별 자산관리, 부양, 은퇴, 건강, 보험, 사기, 상담 연결 | `docs/ARCHITECTURE.md`, `docs/DEMO_SCENARIOS.md` | 충족 |
| 자산·연금·부동산·소비 흐름 통합 분석 | `FamilyWMInsightAgent`, `ManagerWMImpactAgent`, `YoungAdultLifecycleAgent`, demo synthetic events | S1, S3, S6, S8 JSON trace | 충족 |
| 이상거래 탐지와 가족/보호자 알림 | `ParentSafetyAgent`, `LLMRiskReasoningAgent`, `ConsentPrivacyGate` | S1, S2, S7 JSON trace | 충족 |
| 건강·보험 등 이종 데이터와 생활·재무 리스크 연계 | `HealthInsuranceRiskAgent`, `ManagerWMImpactAgent` | S4, S6 JSON trace | 충족 |
| 사용자 특성별 대화·안내 조정 | persona, `intervention_style`, owner/guardian scope, LLM response | S3, S7, S8, S9 JSON trace | 충족 |
| 20대 청년 생애전환 관리 | `YoungAdultLifecycleAgent`가 월세·공과금·아르바이트·군적금·전역 목돈을 점검 | S3, S8 JSON trace | 충족 |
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
| Mock LLM | `python scripts_run_scenarios.py --mock-llm` | 10 scenarios, PASS 38 / FAIL 0 |
| Real Gemma LLM | `python scripts_run_scenarios.py --json-dir runtime/scenario_runs/real-latest` | 10 scenarios, PASS 38 / FAIL 0 |
| LLM path quick check | `python scripts_check_llm_path.py` | 모델 연결, LLM planner 제어 PASS |

## 남은 리스크

- 기능명세서 v2는 이미 있으나, 이번에 추가한 10개 JSON trace와 팀명 `orqan137` 반영 기준으로 v3 업데이트가 필요하다.
- 실제 금융 API, 알림 발송, 상담 예약 시스템은 MVP 범위 밖이며 합성 데이터와 handoff 구조로 시연한다.
- 세금/상속은 확정 세액 계산이 아니라 준비 리스크 triage와 전문가 상담 연결로 표현해야 한다.
- 대회 마감 및 제출 포맷은 공식 DAKER 페이지에서 최종 제출 직전에 한 번 더 확인해야 한다.
