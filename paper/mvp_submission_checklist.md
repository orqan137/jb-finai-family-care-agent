# 우리 가족 안심금융 Agent 제출 체크리스트

## 대회 주제 적합성

선택 주제: 지정주제 1, LifeLong WM AI Agent

서비스명: 우리 가족 안심금융 Agent

핵심 정의: 개인 LifeLong WM을 가족 단위로 확장하되, 가족 구성원의 상세 자산/거래는 기본 비공개로 보호하고, 동의된 범위 안에서만 위험 요약과 알림을 제공하는 Agent orchestration MVP.

## 상세주제 예시 기능 충족 여부

| 대회 예시 기능 | 구현 여부 | 구현 위치 |
| --- | --- | --- |
| 자산, 연금, 부동산 통합 분석 | 충족 | `FamilyWMInsightAgent`, `jb-finai-family-care-agent-be/data/demo_data.json/assets` |
| 개인별 재무 상황에 맞는 인사이트 | 충족 | `LifeStageRouter`, `ManagerWMImpactAgent`, `ChildFinanceCoachAgent` |
| 이상거래 탐지 및 가족/보호자 알림 | 충족 | `ParentSafetyAgent`, `ConsentPrivacyGate`, 보호자 알림 카드 |
| 건강, 보험 등 이종 데이터 연계 | 충족 | `HealthInsuranceRiskAgent`, `jb-finai-family-care-agent-be/data/demo_data.json/health`, `insurance` |
| 사용자 특성별 대화/안내 방식 | 충족 | `life_stage`, `intervention_style`, 세대별 메시지 |
| 상담/영업점 연결 | 충족 | `BankAdvisorHandoffAgent`, `bank_advisors`, `consultations` |
| Agent 오케스트레이션 증명 | 충족 | `trace` 14단계, JSON audit artifact |
| 장기기억/피드백 반영 | 충족 | `ReflectionAgent`, `jb-finai-family-care-agent-be/runtime/memory_runtime.json` |
| 개인정보 보호/동의 기반 공유 | 충족 | `policy.py`, `redact_transaction`, `consents` |

## 실행 산출물

| 산출물 | 상태 |
| --- | --- |
| CLI MVP | `cd jb-finai-family-care-agent-be && python -m src.app.main` |
| 웹 데모 | `cd jb-finai-family-care-agent-be && python -m src.app.main --web --port 8000` |
| API 실행 | `POST /agent/run` |
| 실행 결과 JSON | `jb-finai-family-care-agent-be/runtime/demo_run.json` |
| 장기기억 저장 | `jb-finai-family-care-agent-be/runtime/memory_runtime.json` |
| 기능 설명 | `jb-finai-family-care-agent-be/README.md` |
| 연구/근거 문서 | `paper/` |

## 시연영상 구성

1. 웹 데모 접속
2. Agent 실행 버튼 클릭
3. 통합 WM 요약 카드 설명
4. 부모님 피싱 위험 알림 카드 설명
5. 건강/보험 리스크 카드 설명
6. 은행원 배정/상담 이력 handoff 설명
7. 성인 자녀 프라이버시 차단 카드 설명
8. 10대 자녀 코칭 카드 설명
9. Agent trace에서 오케스트레이션 흐름 확인
10. JSON 보기로 마스킹/정책/장기기억 증명

## 제출 문서에 넣을 강조점

- 단순 금융 챗봇이 아니라 `FamilyOrchestrator`가 하위 Agent를 호출한다.
- 가족 통합을 하되, 가족 간에도 상세 자산은 기본 비공개다.
- 청년, 중년, 고령층의 데이터와 개입 방식이 다르다.
- 알림은 실제 발송보다 승인 가능한 알림 초안으로 구현했다.
- 전담 은행원과 최근 상담 이력도 Agent 입력으로 쓰되, 상담 원문과 민감정보는 동의 범위 안에서만 노출한다.
- 금융상품 추천은 하지 않고, 위험 요약과 상담 연결 권고로 제한했다.
- Gemma는 실행 우선순위와 위험 해석을 담당하고, 정책/마스킹/수치 계산은 규칙 기반 tool과 gate가 검증한다.
