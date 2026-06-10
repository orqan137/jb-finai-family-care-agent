# JB Fin:AI Challenge 제출 전략

확인일: 2026-06-09 KST  
대회 페이지: https://daker.ai/public/hackathons/jb-fin-ai-challenge

## 1. 제출 결론

예선에서 배포 URL은 필수로 보이지 않는다. 제출의 중심은 아래 산출물이다.

필수:

- MVP 제안서 PDF
- 기능명세서 PDF

선택이지만 사실상 제출 권장:

- 시연영상 업로드, 5분 이내, 100MB 이하

운영진은 필요 시 GitHub 링크, 코드, 데모 링크, 기타 보완자료를 요청할 수 있다. 따라서 지금 단계에서는 외부 배포보다 **로컬에서 안정적으로 구동되는 MVP + 시연영상 + PDF 문서**가 우선이다.

## 2. 제출 위치와 마감

대회 페이지의 `[제출]` 탭에서 단계별로 제출한다.

| 제출 단계 | 제출물 | 형식 |
| --- | --- | --- |
| 기능명세서 제출 | 기능명세서 | PDF |
| MVP제안서 및 시연영상 제출 | MVP 제안서, 시연영상 | PDF, 영상 업로드 |

예선 제출 마감: 2026-06-12 10:00 KST

주의:

- 제출 자료는 반드시 PDF로 변환한다.
- 시연영상은 5분 이내, 100MB 제한이다.
- 시연영상은 유튜브/Vimeo 등 외부 검색 노출 가능한 공개 플랫폼에 업로드하면 안 된다.
- 시연영상은 필수는 아니지만 예선 평가 가점 항목이다.

## 3. 배포 여부 판단

예선 제출만 놓고 보면 외부 배포는 필수 아님.

권장 방식:

- FastAPI 서버를 로컬에서 실행한다.
- `http://127.0.0.1:8000` 데모 화면으로 시연영상을 녹화한다.
- 문서에는 “본선/운영진 요청 시 GitHub 또는 데모 링크 제공 가능” 정도로 적는다.

본선까지 고려하면:

- 오프라인 본선에서는 본인 장비로 직접 개발 및 시연 가능해야 한다.
- 인터넷이 불안정해도 돌아가도록 fallback 응답과 합성 데이터를 유지한다.
- 외부 Gemma endpoint가 죽을 수 있으므로 fallback 메시지가 안정적으로 나오게 한다.

## 4. MVP 제안서 작성안

양식의 7개 항목은 유지한다.

### 1. Summary

서비스명: 우리 가족 안심금융 Agent

한줄소개:

가족 구성원의 생애주기와 동의 범위를 고려해 자산, 연금, 건강, 보험, 이상거래 리스크를 통합 관리하는 가족 단위 LifeLong WM AI Agent.

핵심 요약:

- 지정주제 1 LifeLong WM AI Agent를 가족 단위로 확장
- 40~50대 가족 관리자가 고령 부모와 10~20대 자녀를 함께 돌보는 구조
- 가족이라도 상세 자산/소비 정보는 기본 비공개
- Agent가 위험을 판단하고, 필요한 경우 마스킹된 알림과 후속 조치를 제안
- FastAPI 기반 MVP와 데모 UI 구현 완료

### 2. 문제 정의

문제:

- 기존 자산관리 서비스는 개인의 자산 증식 중심으로 설계되는 경우가 많다.
- 실제 중장년층은 본인 은퇴 준비, 부모 의료비/사기 위험, 자녀 금융교육을 동시에 관리해야 한다.
- 가족 구성원 간 지원과 보호는 필요하지만, 성인 자녀나 부모의 상세 재산을 모두 공유하는 것은 프라이버시 침해가 될 수 있다.
- 고령 고객은 보이스피싱, 낯선 이체, 디지털 금융 오사용에 취약하다.

타겟:

- 40~50대 샌드위치 세대 가족 관리자
- 고령 부모
- 20대 성인 자녀
- 10대 미성년 자녀

중요성:

- 금융사기 예방, 고령층 디지털 장벽 완화, 가족 단위 자산관리, 개인정보 보호를 동시에 다룬다.
- JB금융그룹의 은행, 카드, 보험, 자산관리 서비스로 확장 가능하다.

### 3. 제안 솔루션 개요

우리 가족 안심금융 Agent는 가족 구성원의 금융 데이터를 한곳에 모아보되, 모든 정보를 그대로 공유하지 않는다.

Agent 실행 흐름:

1. 가족 구성원과 생애주기 확인
2. 장기 메모리 검색
3. 자산/연금/부동산 통합 요약
4. 이상거래 위험 탐지
5. 동의 범위에 따른 마스킹
6. 건강/보험 리스크 분석
7. 관리자 은퇴 영향 요약
8. 자녀 금융 코칭
9. 실행 결과를 장기 메모리로 저장

프레임워크는 직접 사용하지 않고, LangGraph/AutoGen류의 패턴을 참고해 lightweight orchestration으로 구현했다.

### 4. 주요 기능 정의

| 기능 | 설명 | MVP 구현 |
| --- | --- | --- |
| 가족 생애주기 라우팅 | 고령 부모, 중년 관리자, 성인 자녀, 미성년 자녀별 처리 방식 분리 | O |
| 자산/연금/부동산 통합 요약 | 가족 전체 재무 리스크를 요약 | O |
| 이상거래 탐지 | 고령 부모의 낯선 수취인 고액 이체 감지 | O |
| 보호자 알림 | 개인정보를 마스킹한 위험 알림 생성 | O |
| 건강/보험 연계 | 의료비 증가와 보험 보장 공백을 재무 리스크로 연결 | O |
| 가족 프라이버시 게이트 | 가족이라도 상세 정보는 동의 범위에 따라 차단 | O |
| 10대 용돈 코칭 | 미성년 자녀에게 교육형 금융 메시지 제공 | O |
| 장기 메모리 | 실행 결과를 reflection memory로 저장 | O |
| Agent trace | 판단, 행동, 정책 적용 과정을 감사 로그로 노출 | O |

### 5. 데이터 및 기술 활용

데이터:

- 대회 제공 별도 데이터 없음
- NVIDIA Nemotron-Personas-Korea에서 가상 인물 seed 수집
- 금융 이벤트, 거래, 자산, 보험, 건강 데이터는 합성 데이터로 구성

기술:

- FastAPI backend
- Python rule/tool 기반 금융 분석
- custom lightweight agent orchestration
- Gemma/vLLM 호환 API 연결
- fallback message로 시연 안정성 확보
- JSON trace와 runtime memory 저장

리스크 대응:

- 실제 개인정보 사용 안 함
- 합성 데이터임을 문서에 명시
- 민감정보 마스킹 정책 코드화
- LLM은 알림 문구 보조에만 사용하고, 위험 판단/권한 판정은 deterministic rule로 처리

### 6. 사용자 시나리오

1. 가족 관리자 김민재가 데모 화면에서 Agent 실행 버튼을 누른다.
2. Agent가 가족 구성원의 생애주기와 동의 범위를 확인한다.
3. 고령 부모 계좌에서 낯선 수취인에게 고액 이체 시도가 감지된다.
4. Agent는 위험도를 high로 판정한다.
5. 보호자에게는 금액/수취인을 숨긴 알림만 제공한다.
6. 부모님의 의료비 증가와 보험 공백을 요약한다.
7. 관리자의 은퇴저축 영향은 금액대 중심으로 설명한다.
8. 성인 자녀의 상세 소비내역 요청은 차단한다.
9. 미성년 자녀에게는 용돈 코칭 메시지를 제공한다.
10. 모든 판단과 handoff가 trace로 남고, reflection memory가 갱신된다.

### 7. 기대 효과 및 향후 확장성

기대 효과:

- 고령층 금융사기 조기 감지
- 가족 단위 자산관리 UX 차별화
- 개인정보 보호와 가족 돌봄의 균형
- 은행/카드/보험 데이터를 연계한 종합 WM 서비스 가능성

확장 방향:

- 실제 마이데이터, 카드, 보험, 연금 데이터 연동
- JB금융 계열사별 상담/예약/상품 안내 연결
- 고령자 Slow Banking UI 강화
- 가족 동의 관리와 알림 승인 플로우 고도화
- 위험 판단 평가셋과 내부통제 로그 대시보드 추가

## 5. 기능명세서 작성안

### 1. 서비스 개요

서비스명:

우리 가족 안심금융 Agent

서비스 한줄 소개:

가족의 생애주기와 동의 범위를 고려해 자산, 연금, 보험, 건강, 이상거래 리스크를 통합 관리하는 가족 단위 LifeLong WM AI Agent.

개발 목표:

가족 관리자가 고령 부모와 자녀의 금융 리스크를 함께 살피되, 가족 구성원의 상세 금융정보는 동의 범위에 따라 보호하는 MVP를 구현한다.

타겟 사용자:

40~50대 가족 관리자, 고령 부모, 10~20대 자녀

기대 효과:

금융사기 예방, 가족 재무 리스크 관리, 고령층 디지털 금융 보호, 프라이버시 기반 가족 금융 관리

### 2. 시스템 구성도

```text
사용자/데모 UI
  ↓
FastAPI Backend
  ↓
FamilyOrchestrator
  ↓
LifeStageRouter → MemoryRouter
  ↓
전문 Agent들
  - FamilyWMInsightAgent
  - ParentSafetyAgent
  - HealthInsuranceRiskAgent
  - ManagerWMImpactAgent
  - EstateTaxReadinessAgent
  - ChildFinanceCoachAgent
  ↓
ConsentPrivacyGate
  ↓
Gemma Planner/Reasoner 판단 + fallback
  ↓
응답 카드 + JSON trace + reflection memory
```

### 3. 핵심 기능 명세

| 기능명 | 기능 설명 | 입력/출력 데이터 | 관련 기술 | 구현 여부 |
| --- | --- | --- | --- | --- |
| Agent 실행 | 가족 금융 이벤트를 분석하고 결과를 생성 | requester_id / answer, trace | FastAPI, orchestration | O |
| 생애주기 라우팅 | 가족 구성원별 agent 처리 전략 결정 | family profile / lifecycle_routes | rule router | O |
| 이상거래 탐지 | 낯선 수취인, 고액, 문자 링크 유입 판단 | transaction / risk score | rule scoring | O |
| 프라이버시 게이트 | 동의 범위에 따라 상세 정보 차단/마스킹 | consents, transaction / redacted output | policy engine | O |
| 건강/보험 리스크 | 의료비 증가와 보험 공백 연결 | health, insurance / risk summary | rule analysis | O |
| 은퇴 영향 요약 | 부모 지원이 관리자 은퇴 준비에 미치는 영향 계산 | assets, transactions / summary | financial tool | O |
| 상속/증여 준비 점검 | 확정 세액 계산이 아니라 준비서류, 증여 이력, 상담 필요성 점검 | estate_planning / readiness summary | risk triage | O |
| 자녀 코칭 | 미성년 자녀 용돈 지출 피드백 | allowance tx / coaching message | rule message | O |
| 장기 메모리 | 실행 결과를 reflection으로 저장 | trace / memory item | JSON runtime memory | O |

### 4. 주요 기능 흐름도

```text
Agent 실행 요청
↓
가족 구성원 및 생애주기 확인
↓
동의 범위 및 장기 메모리 조회
↓
자산/연금/부동산 통합 분석
↓
이상거래 탐지
↓
프라이버시 게이트에서 마스킹
↓
건강/보험/은퇴 영향 분석
↓
성인 자녀 정보 접근 차단 또는 동의 요청
↓
미성년 자녀 코칭 생성
↓
trace와 reflection memory 저장
↓
데모 UI와 JSON 결과 반환
```

### 5. 향후 발전 방향

- 실제 금융 API/마이데이터 연동
- 가족 구성원별 동의 설정 UI
- 실제 알림 채널 연동
- 상담 예약/영업점 연결
- 위험 판단 평가셋 구축
- 본선에서는 프론트엔드 개선 및 시연 안정화

### 6. 부록

참고자료:

- ReAct
- Reflexion
- Generative Agents
- MemGPT
- MemoryBank
- AutoGen
- LangGraph류 plan/route/handoff 구조
- NVIDIA Nemotron-Personas-Korea

코드 위치:

- `jb-finai-family-care-agent-be/src/agents/family_wm.py`
- `jb-finai-family-care-agent-be/src/core/policy.py`
- `jb-finai-family-care-agent-be/src/tools/financial_tools.py`
- `jb-finai-family-care-agent-be/src/api/server.py`

### 7. 기능 변경이력

예선 제출 시에는 공란 또는 “예선 MVP 기준 변경 없음”으로 작성.

## 6. 시연영상 구성

권장 길이: 3분 30초 ~ 4분 30초

구성:

1. 0:00-0:25 서비스 소개
2. 0:25-0:50 문제 정의: 가족 돌봄과 프라이버시 충돌
3. 0:50-1:20 시스템 구조: Agent graph 설명
4. 1:20-2:40 데모 실행: `http://127.0.0.1:8000`
5. 2:40-3:30 trace/JSON으로 Agent 판단 근거 확인
6. 3:30-4:10 대회 요구사항 매핑
7. 4:10-4:30 향후 확장

시연에서 반드시 보여줄 화면:

- Agent 실행 버튼
- 보호자 알림 카드
- 성인 자녀 프라이버시 차단 카드
- 실행 계획
- decision summary
- trace
- JSON 보기

## 7. 지금 남은 작업

1. MVP 제안서 PPTX 양식에 위 내용을 넣고 PDF로 export
2. 기능명세서 DOCX 양식에 위 내용을 넣고 PDF로 export
3. 5분 이내 시연영상 녹화
4. 대회 `[제출]` 탭에서 기능명세서 PDF 제출
5. 대회 `[제출]` 탭에서 MVP 제안서 PDF와 시연영상 제출
6. 제출 후 최종 제출 상태 확인
