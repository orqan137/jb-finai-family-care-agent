# 우리 가족 안심금융 Agent — 목표·기능·아키텍처

JB금융그룹 Fin:AI Challenge 지정주제 1 "LifeLong WM AI Agent" 제출용.

## 1. 목표

> 가족 금융 리스크는 함께 돌보되, 민감정보는 끝까지 개인의 것으로 남기는 Family LifeLong WM Agent.

- 개인 자산관리(WM)를 **가족 단위**로 확장한다. 단, 가족이라도 상세 자산·거래·상담 원문은 본인 동의 전 비공개다.
- 기능을 많이 붙인 챗봇이 아니라, **LLM이 판단하고 코드 gate가 지키는 agent 오케스트레이션**이다.
- 한 번 처리한 이상거래 수법은 학습해 **쓸수록 더 잘 막는다** (플레이북 → SKILL.md 승격).

## 2. 기능 (대회 요구 매핑)

| 기능 | 구현 | 대회 요구 |
| --- | --- | --- |
| 자연어 질의 → 실행할 agent를 LLM이 선택·생략 | `LLMPlannerAgent` + `AGENT_REGISTRY` | AI Agent 설계 |
| 자산·연금·부동산 통합 분석 | `FamilyWMInsightAgent` | 예시 기능 1 |
| 이상거래 탐지 → LLM 위험해석 → 마스킹 보호자 알림 | `ParentSafetyAgent`+`LLMRiskReasoningAgent` | 예시 기능 2 |
| 건강·보험 이종데이터 → 재무 리스크 연계 | `HealthInsuranceRiskAgent` | 예시 기능 3 |
| 생애주기·성향별 응답 조정 + 최종 응답 합성 | `intervention_style`+`LLMResponderAgent` | 예시 기능 4 |
| 동의 기반 사생활 보호 (자녀 소비 차단, 금액 밴드 마스킹) | `ConsentPrivacyGate`+`policy.py` | 개인정보·보안 |
| 전담 은행원 핸드오프 + 상담 이력 연결 | `BankAdvisorHandoffAgent` | 차별 기능 |
| 부양→은퇴 영향, 상속/증여 준비 점검, 20대 생애전환, 10대 용돈 코칭 | `ManagerWMImpactAgent`/`EstateTaxReadinessAgent`/`YoungAdultLifecycleAgent`/`ChildFinanceCoachAgent` | 개인별 인사이트 |
| 반복 패턴 학습: 플레이북 → 위험 가중 → SKILL.md 승격 | `memory/playbook.py`+`memory/skills.py` | 혁신성·확장성 |
| 장기기억: reflection + MEMORY.md 운영원칙 누적 | `ReflectionAgent`+`memory/store.py` | 장기기억/피드백 |

## 3. 아키텍처

```
질의(query, requester_id)
  → LLMPlannerAgent      [LLM] 실행할 agent·우선순위 선택
       ↑ 기억 주입: known_playbooks + known_skills + memory_tags
  → MemorySecurityGate   분석용/응답노출용 기억 분리        (생략 불가)
  → 도메인 Agent ×8       planner가 고른 것만, 고른 순서로 실행
       └ ParentSafety: fraud_score(tool) + 플레이북 재발 가중(+0.05/회, ≤0.15)
                       → LLMRiskReasoningAgent [LLM] 위험 해석
  → ConsentPrivacyGate   동의 scope 판정·마스킹             (생략 불가)
  → LLMResponderAgent    [LLM] gate 통과 요약만으로 최종 응답
  → Playbook memory distillation
                         패턴 학습 → 3회 검증 시 SKILL.md 승격
  → ReflectionAgent      [LLM] 운영 원칙 → reflection + MEMORY.md
  → answer 카드 12개 + 전 과정 JSON trace
```

### 4대 원칙 ↔ 코드

| 원칙 | 구현 위치 |
| --- | --- |
| LLM-as-brain (판단 4곳, 모델 교체 가능) | `agents/planner·risk_reasoner·responder·reflection.py`, `.env`의 `LLM_*` |
| Tool/Gate 검증 (계산·마스킹은 결정적 코드) | `tools/financial_tools.py`, `core/policy.py`, `gates/` |
| Privacy-first (LLM 입력조차 마스킹 요약만) | gate 선차단, 플레이북·스킬 비식별 저장 |
| 학습하는 기억 4계층 | trace(단기) → reflection/MEMORY.md(에피소드) → playbook(절차 JSON) → SKILL.md(검증 스킬) |

### 폴더 구조 (CrewAI/Hermes 관례)

```
src/
├── orchestrator.py      실행 루프 (조립·순서만)
├── agents/              [LLM 판단] planner·risk_reasoner·responder·reflection + registry
│   └── domain/          [업무 도메인 8개] parent_safety, family_insight, ...
├── memory/              store(에피소드) · playbook(절차) · skills(SKILL.md/MEMORY.md)
├── gates/               consent_gate · memory_gate (planner가 생략 불가)
├── tools/               순수 계산 함수 (LLM 없음)
├── core/                config · llm_client · policy · data_store · trace
└── api/ · app/          FastAPI · CLI
```

## 4. 검증 상태

- 단위테스트 20개 (페르소나 9 + 플레이북 6 + 스킬 5) — 통과
- 페르소나 시나리오 자동 체크 38개 × 2경로(mock·real Gemma) — 통과
- API 전수: `/agent/run` 200, 불량 요청 400, `/memory/{playbooks,skills,reflections}` 200
- 실 LLM(Gemma) 시연 검증: `python scripts_check_llm_path.py` → LLM planner 제어 PASS
- 시나리오별 JSON trace: `python scripts_run_scenarios.py --mock-llm` → `runtime/scenario_runs/latest/index.json`
- 실제 Gemma JSON trace: `python scripts_run_scenarios.py --json-dir runtime/scenario_runs/real-latest` → `runtime/scenario_runs/real-latest/index.json`
- 시나리오별 기대 결과 표: `docs/DEMO_SCENARIOS.md`
