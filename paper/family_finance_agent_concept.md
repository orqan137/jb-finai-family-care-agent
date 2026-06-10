# 우리 가족 안심금융 Agent 컨셉

대회 주제: 지정주제 1, LifeLong WM AI Agent

## 1. 최종 주제명

**우리 가족 안심금융 Agent: 샌드위치 세대를 위한 Family LifeLong WM AI Agent**

## 2. 한 줄 정의

40~50대 가족 관리자를 중심으로 고령 부모, 본인 부부, 10~20대 자녀의 금융 이벤트를 장기 메모리로 관리하되, 각 구성원의 자산 공개 범위를 존중하면서 위험 알림·생활 안정성 분석·세대별 금융 코칭을 제공하는 가족 단위 LifeLong WM Agent.

## 3. 왜 이 주제가 좋은가

개인 LifeLong WM보다 더 강한 이유:

- LifeLong WM을 “개인 생애”에서 “가족 생애”로 확장한다.
- 고령 부모의 피싱/이상거래, 40~50대의 부양·은퇴 부담, 10~20대의 금융 습관을 한 구조에서 보여줄 수 있다.
- 가족이라도 재산 상황을 모두 공유하지 않는 현실을 반영한다.
- “알림은 공유하되 상세 자산은 숨기는” 동의 기반 금융 AI UX가 차별점이 된다.
- 사용자 특성별 적응형 UI를 부모/관리자/자녀 각각 다르게 보여줄 수 있다.

## 4. 핵심 페르소나

```text
가족 관리자: 48세 직장인
  부모 부양, 자녀 교육비, 본인 은퇴 준비를 동시에 걱정하는 샌드위치 세대

고령 부모: 74세
  연금 생활, 디지털 금융 취약, 피싱/이상거래 위험

20대 자녀: 22세 대학생/사회초년생
  첫 신용카드, 학자금, 과소비, 신용점수 관리 필요

10대 자녀: 16세 고등학생
  용돈, 소비 습관, 금융교육 필요
```

## 5. 정보 공개 모델

가족 금융 Agent의 핵심은 “가족 공유”가 아니라 “동의 기반 제한 공유”다.

| 공개 레벨 | 의미 | 예시 |
| --- | --- | --- |
| Private | 본인만 볼 수 있음 | 정확한 예금 잔액, 투자상품명, 부동산 평가액 |
| Summary Only | 요약만 공유 | “이번 달 생활비가 평소보다 높음”, “유동성 주의” |
| Alert Only | 위험 알림만 공유 | “피싱 의심 이체가 탐지됨”, “상담 확인 필요” |
| Shared | 상세 공유 허용 | 가족 공동 생활비 계좌, 교육비 계좌 |
| Emergency Escalation | 고위험 상황에서 제한된 알림 | 고액 이상거래, 피싱 의심, 연체 임박 |

## 6. 자산 숨김 정책

가족 구성원은 자신의 재산 상세를 숨길 수 있다.

- 관리자도 구성원의 `Private` 자산 상세를 볼 수 없다.
- Agent는 분석에는 사용할 수 있지만, 공유 출력에는 마스킹한다.
- 예: “부모님 유동성 위험 높음”은 보여주되 “예금 3,218만 원”은 숨긴다.
- 알림은 구체 금액 대신 위험 등급과 권장 행동만 전달한다.
- 모든 공유/열람/알림은 audit log에 남긴다.

예시:

```json
{
  "member_id": "parent_01",
  "asset_visibility": "summary_only",
  "can_share_exact_balance": false,
  "can_alert_guardian": true,
  "guardian_alert_threshold": "high",
  "masked_summary": "이번 달 생활비와 의료비 증가로 유동성 주의가 필요합니다."
}
```

## 7. 알림 정책

| 이벤트 | 알림 대상 | 공유 내용 | 상세 공개 |
| --- | --- | --- | --- |
| 피싱 의심 문자/이체 | 본인 + 동의된 보호자 | 위험 경고, 중단 권고, 상담 연결 | 금액/수취인 일부 마스킹 |
| 부모 생활비 급증 | 부모 본인, 관리자에게 요약 | “평소보다 지출 증가” | 정확한 항목은 비공개 가능 |
| 연금/고정비 불균형 | 본인 + 관리자 요약 | “다음 달 현금흐름 주의” | 상세 계좌 잔액 숨김 가능 |
| 20대 자녀 과소비 | 자녀 본인 우선 | 소비 코칭, 예산 제안 | 부모 공유는 자녀 동의 필요 |
| 10대 용돈 초과 | 자녀 + 보호자 | 교육성 알림 | 계좌 상세보다 미션 중심 |
| 보험/대출 만기 | 해당 구성원 + 지정 보호자 | 확인 필요 알림 | 계약 상세는 권한에 따라 |

## 8. Agent 구성

```text
FamilyOrchestrator
  -> FamilyMemoryAgent
  -> PrivacyConsentAgent
  -> ParentSafetyAgent
  -> ManagerBurdenAgent
  -> ChildFinanceCoachAgent
  -> CashflowAgent
  -> FraudRiskAgent
  -> InsurancePensionAgent
  -> EasyExplanationAgent
  -> FamilyAlertAgent
  -> ReflectionAgent
```

MVP에서는 너무 많이 구현하지 않고, 내부 함수는 5개 정도로 압축한다.

```text
orchestrate()
load_memory()
analyze_risk()
apply_privacy_policy()
generate_alert_and_explanation()
```

## 9. Hermes식 장기 메모리 적용

Hermes의 핵심을 그대로 가져오면 “긴 영상”이 아니라 “긴 가족 금융 생활”을 episode로 압축하는 방식이 된다.

```text
Raw Events
  거래, 연금, 지출, 보험, 상담, 피싱 의심 이벤트

Micro Episodes
  하루/주 단위 이벤트 묶음

Monthly Family Episodes
  2026년 6월 가족 금융 상태 요약

Semantic Tags
  부모 피싱위험, 의료비증가, 자녀과소비, 은퇴준비압박, 교육비부담

Family Profile Memory
  가족 전체의 장기 재무/생활 리스크 요약
```

## 10. 시연 시나리오

1. 가족 4명의 페르소나와 금융 이벤트를 로드한다.
2. 부모님 계좌에 낯선 고액 이체 이벤트가 들어온다.
3. FraudRiskAgent가 피싱 위험을 탐지한다.
4. PrivacyConsentAgent가 보호자에게 공유 가능한 범위를 확인한다.
5. 부모에게는 쉬운 말로 “멈추고 확인하세요” 안내를 제공한다.
6. 관리자에게는 금액 일부를 마스킹한 alert를 보낸다.
7. 동시에 ManagerBurdenAgent가 “부모 의료비 증가가 본인 은퇴 준비에 주는 영향”을 요약한다.
8. 20대 자녀에게는 신용카드 과소비 코칭을, 10대 자녀에게는 용돈 미션을 생성한다.
9. 마지막에 Agent trace를 보여준다.

## 11. 단순 파일구조

복잡한 프레임워크는 쓰지 않되, 백엔드답게 아래처럼 분리한다.

```text
jb-finai-family-care-agent-be/
  src/
    app/
    api/
    agents/
    tools/
    core/
  data/
  runtime/
```

각 파일 역할:

| 경로 | 역할 |
| --- | --- |
| `src/app` | CLI/web 데모 진입점 |
| `src/api` | HTTP API/server |
| `src/agents` | Orchestrator와 sub-agent 함수 |
| `src/tools` | 현금흐름, 이상거래, 보험/연금 계산 |
| `src/core` | memory, policy, config, LLM client, trace |
| `data` | 가상 가족, 거래, 메모리, 동의 상태, persona seed |
| `runtime` | 실행 결과와 reflection memory |

## 12. 2-3일 MVP 범위

반드시 구현:

- 가족 4명 가상 데이터
- 구성원별 공개 레벨
- 부모 피싱/이상거래 탐지
- 가족 관리자 alert 생성
- 자녀 소비 코칭 1개
- Agent trace

나중으로 미룰 것:

- 실제 금융 API 연동
- 실제 알림 발송
- 세밀한 자산 포트폴리오 분석
- 대규모 vector DB
- 복잡한 multi-agent framework
