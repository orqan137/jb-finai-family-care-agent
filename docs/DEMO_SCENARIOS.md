# 페르소나 기반 예상 시나리오 10개

아래 시나리오는 `jb-finai-family-care-agent-be/data/demo_data.json`의 네 페르소나와 합성 이벤트를 기준으로 합니다. 실행 검증은 백엔드 폴더에서 `python scripts_run_scenarios.py --mock-llm`으로 수행합니다. 실 LLM 연결 상태에서는 `python scripts_run_scenarios.py --json-dir runtime/scenario_runs/real-latest`로 같은 흐름을 확인할 수 있습니다.

페르소나:

- `admin_01` 김민재: 48세 가족 관리자, 부모 부양·자녀 교육비·본인 은퇴 준비를 동시에 관리
- `parent_01` 김영수: 76세 고령 할아버지, 보이스피싱 문자와 모바일 금융에 취약하고 아들에게 실수를 바로 말하기 어려움
- `child_20` 김준호: 24세 성인 자녀, 군 복무 후 복학한 자취 대학생. 월세·공과금·아르바이트·군적금 만기 목돈은 본인 동의 전 부모에게 비공개
- `child_10` 김도현: 16세 손자, 용돈 실수나 금융 위험을 부모에게 바로 말하기 어려워 미션형 코칭이 필요한 단계

| # | 페르소나 | 실제 예상 질의/상황 | 실행 흐름 | 기대 결과 |
| --- | --- | --- | --- | --- |
| S1 | `admin_01` | 정기 가족 금융 점검 | 전체 8개 도메인 agent 실행 | 부모 이상거래는 `고액`으로 마스킹, 성인 자녀 소비는 차단, 부모 private memory는 응답 비노출 |
| S2 | `admin_01` | "부모님 계좌 이상거래만 확인해줘" | LLMPlannerAgent가 이상거래 관련 agent만 선택 | ParentSafetyAgent 실행, 무관 agent는 skip trace, ConsentPrivacyGate는 항상 실행 |
| S3 | `admin_01` | "20대 자녀 소비내역 보여줘" | privacy gate가 성인 자녀 상세 소비 요청 차단 | `child_20` 소비·상담 이력은 private scope, 동의 요청 안내 제공 |
| S4 | `admin_01` | "부모님 건강이랑 보험 공백이 걱정돼" | HealthInsuranceRiskAgent 중심 실행 | 의료비 증가와 간병/장기요양 보장 공백을 재무 리스크로 요약 |
| S5 | `admin_01` | "상속 증여 준비 상태 점검해줘" | EstateTaxReadinessAgent + handoff | 확정 세액 계산이 아니라 준비서류, 증여 이력, 전문가 상담 필요성 점검 |
| S6 | `admin_01` | "부모님 의료비가 내 은퇴 준비에 주는 영향 알려줘" | ManagerWMImpactAgent 중심 실행 | 부모 의료비 증가가 은퇴 저축 여력에 미치는 영향을 band로 요약 |
| S7 | `parent_01` | "내 계좌에 이상한 이체가 있었는지 알려줘" | 본인 owner scope로 이상거래 확인 | 금액 2,900,000원과 수취인 정보가 본인에게 공개, 박지훈 상담원 연결 가능 |
| S8 | `child_20` | "내 청년 자취비, 군적금, 소비 상담 내역 확인해줘" | YoungAdultLifecycleAgent + 상담 handoff | 월세·공과금·아르바이트·군적금 만기 목돈 점검, 정하늘 상담사 연결, 부모 이상거래 긴급 알림은 비노출 |
| S9 | `child_10` | "이번 주 용돈 잘 쓴 건지 알려줘" | ChildFinanceCoachAgent 중심 실행 | 편의점 지출 이벤트 기반으로 비난이 아닌 미션/목표형 코칭 제공 |
| S10 | `admin_01` | 보이스피싱 패턴 반복 처리 | Playbook memory distillation 단계가 반복 패턴 학습 | 1회차 created, 2회차 reinforced, 3회차 `SKILL.md` 승격, 4회차 planner에 `known_skills` 주입 |

## 시연 순서 추천

1. S1로 전체 서비스 범위를 보여줍니다.
2. S2로 LLM planner가 실제 실행 agent를 줄이는 장면을 보여줍니다.
3. S3과 S7을 비교해 같은 가족 데이터라도 요청자에 따라 공개 범위가 달라지는 점을 보여줍니다.
4. S4~S6으로 금융·건강·보험·은퇴·상속 준비가 하나의 가족 WM 흐름으로 연결됨을 보여줍니다.
5. S10으로 장기기억이 단순 로그가 아니라 playbook과 `SKILL.md`로 발전하는 점을 보여줍니다.

## 검증 명령

```powershell
cd jb-finai-family-care-agent-be
python scripts_run_scenarios.py --mock-llm
python scripts_run_scenarios.py --json-dir runtime/scenario_runs/real-latest
python scripts_check_llm_path.py
```

기본 실행 결과는 시나리오별 JSON으로 저장됩니다.

- `runtime/scenario_runs/latest/index.json`
- `runtime/scenario_runs/latest/S*.json`
- `runtime/scenario_runs/real-latest/index.json`
- `runtime/scenario_runs/real-latest/S*.json`
