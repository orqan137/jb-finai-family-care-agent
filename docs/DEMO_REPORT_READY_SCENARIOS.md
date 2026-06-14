# 시연 보고서용 Agent 파이프라인과 시나리오

## 한 문장 소개

우리 가족 안심금융 Agent는 가족 금융 데이터를 한 화면에 모으는 서비스가 아니다. 가족에게 다 말하지 않아도 위험은 혼자 떠안지 않도록, 요청자와 동의 범위를 먼저 판단한 뒤 필요한 전문 agent만 실행하고 민감정보를 차단한 결과만 상담과 다음 행동으로 연결하는 가족 단위 LifeLong WM Agent다.

## 문제 정의

할아버지는 보이스피싱 실수나 의심 이체를 아들에게 말하기 부끄러울 수 있다. 손자는 월세, 공과금, 군적금 만기 목돈, 고위험 투자 유혹을 부모에게 바로 알리고 싶지 않을 수 있다. 이 서비스에서 프라이버시는 위험을 숨기는 장치가 아니라, 가족에게 모든 것을 공개하지 않고도 은행과 agent의 도움을 받아 해결하게 하는 안전장치다.

## 시연 파이프라인

```mermaid
flowchart LR
  A["사용자 질의<br/>requester_id + query"] --> B["LLMPlannerAgent<br/>실행 agent 선택"]
  B --> C["MemorySecurityGate<br/>장기기억 노출 통제"]
  C --> D["Domain Agents x8<br/>금융 리스크 분석"]
  D --> E["ConsentPrivacyGate<br/>동의 범위·마스킹"]
  E --> F["LLMResponderAgent<br/>최종 응답 합성"]
  F --> G["JSON Trace<br/>시연·심사 증거"]
  G --> H["Playbook / Reflection<br/>반복 패턴 학습"]
```

## Agent 역할 강조

| Agent | 보고서에서 강조할 역할 |
| --- | --- |
| `LLMPlannerAgent` | 질의 의도를 읽고 실행할 agent와 제외할 agent를 결정한다. |
| `ParentSafetyAgent` | 고령 부모의 문자 링크·신규 수취인·고액 이체 위험을 탐지한다. |
| `YoungAdultLifecycleAgent` | 20대 자녀의 월세, 공과금, 아르바이트, 군적금, 전역 목돈을 생애전환 리스크로 점검한다. |
| `ConsentPrivacyGate` | 가족이라도 성인 자녀의 상세 소비·군적금·상담 이력은 본인 동의 전 차단한다. |
| `BankAdvisorHandoffAgent` | agent 판단을 전담 은행원 상담으로 이어준다. |
| `Playbook memory distillation` | 반복되는 이상거래 패턴을 비식별 playbook으로 누적하는 장기기억 단계다. |

## 발표용 핵심 시나리오

| # | 장면 | 실행 agent | 보여줄 증거 |
| --- | --- | --- | --- |
| S1 | 40대 관리자가 가족 전체를 정기 점검 | 전체 8개 domain agent | 부모 이상거래는 `고액`으로 마스킹, 성인 자녀 정보는 차단 |
| S2 | 부모님 이상거래만 묻는 표적 질의 | `ParentSafetyAgent` 중심 | LLM planner가 무관 agent를 제외한 trace |
| S3 | 관리자가 20대 자녀 소비내역 요청 | `YoungAdultLifecycleAgent` + privacy gate | 자취비·군적금 상세도 본인 동의 전 비공개 |
| S4 | 부모 건강/보험 공백 걱정 | `HealthInsuranceRiskAgent` | 건강·보험 데이터를 재무 리스크로 연결 |
| S5 | 상속·증여 준비 점검 | `EstateTaxReadinessAgent` | 세액 확정이 아니라 준비서류·전문 상담 리스크 |
| S6 | 부모 의료비가 은퇴준비에 미치는 영향 | `ManagerWMImpactAgent` | 의료비 증가가 은퇴 저축 여력에 미치는 영향 |
| S7 | 고령 부모 본인이 의심 이체 확인 | `ParentSafetyAgent` | 본인에게는 2,900,000원과 수취인 공개 |
| S8 | 20대 자녀 본인이 자취비·군적금·상담 확인 | `YoungAdultLifecycleAgent` + `BankAdvisorHandoffAgent` | 월세·공과금·아르바이트·군적금 만기 목돈과 정하늘 상담사 연결 |
| S9 | 10대 자녀가 용돈 코칭 요청 | `ChildFinanceCoachAgent` | 편의점 지출을 미션형 코칭으로 전환 |
| S10 | 반복 이상거래 패턴 학습 | `Playbook memory distillation` | 1회 생성, 2회 강화, 3회 `SKILL.md` 승격 |

## PPT에 넣을 차별점

- **20대 세분화**: 단순 청년 소비가 아니라 자취 대학생의 월세·공과금과 군 복무 후 전역 목돈을 함께 다룬다.
- **가족 관리와 개인 정보의 균형**: 가족 관리자는 위험 신호와 동의 요청만 보고, 성인 자녀 본인은 상세 내역과 상담 이력을 본다.
- **말하기 어려운 실수의 해결 경로**: 부모나 자녀에게 바로 말하기 어려운 금융 위험도 본인 확인과 은행원 상담으로 조용히 해결한다.
- **Agent 실행 증거**: 모든 시나리오는 `executed_agents`, `skipped_agents`, `steps`, `agent_reply`가 JSON으로 남는다.
- **은행 연결**: agent 판단은 조언에서 끝나지 않고 전담 은행원 handoff로 이어진다.
- **장기기억**: 보이스피싱 반복 패턴은 playbook과 `SKILL.md`로 축적된다.

## JSON 산출물 위치

```text
jb-finai-family-care-agent-be/runtime/scenario_runs/young-adult-mock-20260614/index.json
jb-finai-family-care-agent-be/runtime/scenario_runs/young-adult-real-20260614/index.json
```

시연 영상에서는 S1, S3, S8, S10을 우선 촬영하면 agent 오케스트레이션, 프라이버시, 20대 생애전환, 장기기억을 한 번에 보여줄 수 있다.
