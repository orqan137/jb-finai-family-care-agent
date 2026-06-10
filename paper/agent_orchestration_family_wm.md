# 우리 가족 안심금융 Agent: 오케스트레이션 설계

대회 주제: 지정주제 1, LifeLong WM AI Agent

최종 방향: 40~50대 가족 관리자를 중심으로 고령 부모, 성인 자녀, 미성년 자녀를 함께 관리하되, 가족 구성원별 자산과 소비 정보는 동의 범위 안에서만 공유하는 Family LifeLong WM Agent.

## 1. 프레임워크 사용 판단

이번 MVP에서는 LangGraph, AutoGen, CrewAI 같은 에이전트 프레임워크를 직접 쓰지 않는다.

이유는 다음과 같다.

- 2~3일 안에 시연 영상을 만들어야 하므로 설치/학습/디버깅 비용을 줄여야 한다.
- 대회에서 중요한 것은 프레임워크 사용 여부가 아니라, 금융 문제를 Agent 구조로 잘 풀었는지다.
- 가족 금융은 개인정보, 동의, 마스킹 정책이 핵심이므로 프레임워크보다 명시적인 정책 코드가 더 안전하다.
- 발표에서는 `agent_graph`, `execution_plan`, `trace`, `reflection memory`를 보여주면 충분히 에이전트 오케스트레이션으로 설명 가능하다.

따라서 프레임워크는 참고만 하고, 필요한 패턴을 직접 구현한다.

## 2. 참고한 에이전트 패턴

| 참고 패턴 | 출처/계열 | MVP 적용 |
| --- | --- | --- |
| Plan-and-Execute | Plan-and-Solve, LangGraph | `FamilyOrchestrator`가 실행 계획을 만들고 순차 실행 |
| Role-based Agents | AutoGen, CAMEL | WM, 이상거래, 보험/건강, 자녀 코칭 agent 역할 분리 |
| Tool Use | ReAct, Toolformer | 금융 계산과 정책 판정을 함수 tool로 분리 |
| Memory Routing | MemGPT, MemoryBank, Hermes류 장기기억 | private/profile/event memory를 검색하고 reflection 기록 |
| Reflection | Reflexion, Generative Agents | 실행 결과에서 다음 상담에 필요한 운영 원칙 저장 |
| Critic/Gate | multi-agent critic 패턴 | `ConsentPrivacyGate`가 agent 결과를 마스킹/차단 |
| Audit Trace | 금융/규제형 agent 설계 | 모든 판단을 trace로 남겨 시연과 설명에 사용 |

## 3. 현재 구현 구조

```text
FamilyOrchestrator
 -> LifeStageRouter
 -> MemoryRouter
 -> MemorySecurityGate
 -> FamilyWMInsightAgent
 -> ParentSafetyAgent
 -> ConsentPrivacyGate
 -> HealthInsuranceRiskAgent
 -> ManagerWMImpactAgent
 -> EstateTaxReadinessAgent
 -> ConsentPrivacyGate
 -> ChildFinanceCoachAgent
 -> ReflectionAgent
```

핵심은 LLM이 모든 것을 결정하지 않는 구조다.

- LLM: 실행 우선순위 판단, 위험 해석, 다음 행동 및 알림 문구 생성
- 코드 정책: 동의 범위, 마스킹, 공유 가능 여부 판정
- 금융 tool: 이상거래 점수, 의료비 부담, 은퇴 영향 계산
- 메모리 보안: private memory는 분석에는 쓰되 응답 노출은 소유자 또는 동의 범위로 제한
- trace: 실행 감사 로그
- reflection memory: 다음 실행에 반영할 장기 기억

## 4. 전문 Agent 역할

| Agent | 역할 | 산출물 |
| --- | --- | --- |
| `FamilyOrchestrator` | 전체 실행 계획 수립 | `execution_plan` |
| `LifeStageRouter` | 청소년, 청년, 중년 관리자, 고령 부모별 처리 경로 결정 | `lifecycle_routes` |
| `MemoryRouter` | 분석에 필요한 장기 메모리 검색 | memory id bundle |
| `MemorySecurityGate` | 분석에 사용한 장기 메모리와 응답에 노출 가능한 메모리를 분리 | memory exposure policy |
| `FamilyWMInsightAgent` | 자산, 연금, 부동산 통합 요약 | 가족 WM 요약 |
| `ParentSafetyAgent` | 고령 부모 이상거래 탐지 | 위험 점수, 위험 사유 |
| `ConsentPrivacyGate` | 가족 간 공유 가능 범위 판단 | 허용/차단/마스킹 결과 |
| `HealthInsuranceRiskAgent` | 건강/보험 정보를 재무 리스크와 연결 | 보험 공백/의료비 리스크 |
| `ManagerWMImpactAgent` | 부모 부양이 관리자 은퇴 준비에 미치는 영향 계산 | 은퇴저축 영향 요약 |
| `EstateTaxReadinessAgent` | 상속/증여 확정 세액이 아니라 준비 리스크와 상담 필요성 점검 | 상속/증여 준비 체크리스트 |
| `ChildFinanceCoachAgent` | 미성년 자녀 용돈 코칭 | 교육형 메시지 |
| `ReflectionAgent` | 실행 결과를 장기 메모리로 저장 | reflection item |

## 5. 가족 프라이버시 모델

| 범위 | 의미 | 예시 |
| --- | --- | --- |
| `private` | 본인만 열람 | 성인 자녀 상세 소비, 개인 투자상품 |
| `summary_only` | 요약만 공유 | 부모님 의료비 증가 추세 |
| `alert_only` | 고위험 이벤트만 알림 | 의심 이체, 보이스피싱 위험 |
| `guardian_summary` | 보호자에게 제한 요약 | 미성년 자녀 용돈 코칭 결과 |
| `emergency_only` | 긴급 상황에서만 제한 공유 | 고액 이상거래 |
| `shared` | 동의된 상세 공유 | 가족 공동 생활비 예산 |

이 모델 때문에 가족 단위 서비스를 하면서도 “가족이라도 숨길 것은 숨긴다”는 차별점이 생긴다.

## 6. 대회 요구사항 매핑

| 대회 예시 기능 | 구현 방향 |
| --- | --- |
| 자산, 연금, 부동산 통합 분석 | `FamilyWMInsightAgent`가 가족 단위 요약 생성 |
| 이상거래 탐지 및 가족/보호자 알림 | `ParentSafetyAgent`가 탐지하고 `ConsentPrivacyGate`가 마스킹 |
| 건강, 보험 등 이종 데이터 연계 | `HealthInsuranceRiskAgent`가 의료비 증가와 보험 공백 연결 |
| 상속/증여 준비 리스크 | `EstateTaxReadinessAgent`가 세액 확정 계산이 아니라 준비서류와 상담 필요성 triage |
| 사용자 특성별 대화/안내 방식 조정 | `LifeStageRouter`가 생애주기별 intervention style 적용 |
| AI Agent 서비스 | agent graph, execution plan, trace, memory를 API와 UI에 노출 |

## 7. 2~3일 MVP 범위

반드시 구현할 것:

- 가족 4명 가상 페르소나
- 구성원별 동의/공유 범위
- 고령 부모 이상거래 탐지
- 보호자에게 마스킹된 알림
- 성인 자녀 상세 소비내역 차단
- 10대 자녀 용돈 코칭
- agent trace 출력
- reflection memory 저장
- FastAPI 백엔드와 데모 UI

버릴 것:

- 실제 금융 API 연동
- 실제 문자/카카오 알림 발송
- 복잡한 agent framework 의존성
- 실시간 멀티턴 채팅 UI
- 과도한 파일 구조

## 8. 발표 포인트

“이 서비스는 단순 가족 가계부가 아니라, 가족 구성원별 생애주기와 동의 범위를 이해하는 금융 Agent입니다. Agent가 가족 전체의 재무 리스크를 통합적으로 보되, 민감한 정보는 가족에게도 그대로 공개하지 않고 필요한 수준으로만 알립니다.”
