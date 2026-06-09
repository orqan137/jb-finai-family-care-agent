# 제출 초안 원문

- 팀명: 팀명 입력 필요
- 서비스명: 우리 가족 안심금융 Agent
- 주제: 지정주제 1. 개인 라이프케어 AI - LifeLong WM AI Agent
- 작성일: 2026.06.09

## MVP 제안서 슬라이드별 원문

### Slide 1. JB금융그룹 Fin:AI Challenge

우리 가족 안심금융 Agent
MVP 제안서
팀명 입력 필요

### Slide 2. 1. Summary

팀명: 팀명 입력 필요
팀원: 팀원 정보 입력 필요
서비스명: 우리 가족 안심금융 Agent
주제: 지정주제 1. 개인 라이프케어 AI - LifeLong WM AI Agent

한줄소개: 가족 구성원의 생애주기와 동의 범위를 고려해 자산, 연금, 건강, 보험, 이상거래 리스크를 통합 관리하는 가족 단위 LifeLong WM AI Agent.

MVP 범위: FastAPI 기반 agent orchestration, persona/합성 금융 이벤트, privacy/memory gate, JSON trace, 로컬 Gemma/vLLM 문구 생성 보조.

### Slide 3. 2. 문제 정의 (Problem Definition)

문제 1. 개인 중심 WM은 실제 가족 돌봄 구조를 반영하지 못함
- 40~50대 관리자는 부모 부양, 본인 은퇴, 자녀 교육/소비를 동시에 관리
- 고령 부모는 금융사기와 의료비 증가에 취약

문제 2. 가족 돌봄과 프라이버시가 충돌
- 가족이라도 상세 자산, 소비, 건강, 상속 정보는 숨길 필요가 있음
- 필요한 것은 전면 공유가 아니라 동의 범위 기반 요약/알림

해결 목표: 위험은 조기에 감지하고, 민감정보는 최소 노출하며, 상담/알림/교육 행동으로 연결

### Slide 4. 3. 제안 솔루션 개요 (Solution Overview)

FamilyOrchestrator가 요청자와 가족 구성원 생애주기를 판단한 뒤 전문 Agent를 순차 실행합니다.

실행 흐름
1) LifeStageRouter: 고령 부모, 가족 관리자, 성인/미성년 자녀 분기
2) MemoryRouter + MemorySecurityGate: 분석용 기억과 응답 노출 기억 분리
3) 전문 Agent: WM 요약, 이상거래, 건강/보험, 은퇴 영향, 상속/증여 준비, 자녀 코칭
4) ConsentPrivacyGate: 동의 범위별 마스킹
5) ReflectionAgent: 실행 결과를 장기 메모리로 저장

LLM은 금융 판단 주체가 아니라 보호자 알림 문구 생성 보조로 사용합니다.

### Slide 5. 4. 주요 기능 정의 (Key Features)

1. 가족 생애주기 라우팅: 구성원별 데이터 요구와 안내 방식 분리
2. 이상거래 탐지: 고액, 신규 수취인, 문자/링크 유입 신호 탐지
3. ConsentPrivacyGate: 가족이라도 상세 정보는 기본 비공개
4. MemorySecurityGate: private memory 원문은 소유자에게만 노출
5. 건강/보험 리스크: 의료비 증가와 보장 공백 연결
6. 은퇴 영향 요약: 부모 부양비가 관리자 저축 여력에 미치는 영향 band 산출
7. 상속/증여 준비 점검: 확정 세액 계산이 아닌 상담 필요성 triage
8. Agent trace: 판단 근거와 정책 적용 과정을 JSON으로 확인

### Slide 6. 5. 데이터 및 기술 활용 (Data & Tech)

데이터
- NVIDIA Nemotron 기반 공개 persona seed를 생애주기별로 샘플링
- 실제 개인정보 없이 합성 가족, 거래, 자산, 보험, 건강, 상속 준비 이벤트 구성

기술
- FastAPI backend: /agent/run, /health, /persona/summary, /memory/reflections
- Custom lightweight orchestration: 복잡한 framework 대신 명시적 agent graph 구현
- Tool layer: fraud_score, health_insurance_risk, estate_tax_readiness 등 룰 기반 판단
- LLM endpoint: 로컬 Gemma/vLLM 또는 fallback 메시지

제약 대응
- 실제 금융 API 미제공: 합성 이벤트 기반 시연
- 고위험 판단: 투자/세무 확정 조언 대신 상담/확인 필요성 안내

### Slide 7. 6. 사용자 시나리오 / 유즈케이스 (User Scenario)

시나리오: 48세 가족 관리자 김민재
1) 부모님 계좌에서 낯선 수취인 대상 고액 이체 시도 감지
2) 보호자에게 금액/수취인을 마스킹한 알림 카드 생성
3) 부모님의 의료비 증가와 보험 보장 공백을 재무 리스크로 요약
4) 부모 부양비가 관리자 은퇴 저축 여력에 미치는 영향 제시
5) 상속/증여는 세액 계산이 아니라 준비서류와 상담 필요성을 점검
6) 성인 자녀 소비내역은 동의 없이는 차단
7) 미성년 자녀에게는 용돈 코칭 메시지 제공
8) 모든 판단은 trace와 reflection memory로 기록

### Slide 8. 7. 기대 효과 및 향후 확장성 (Expected Impact)

기대 효과
- 가족 단위 금융 위험을 조기 탐지하면서 민감정보 노출을 최소화
- 고령층 금융사기 대응, 중장년 은퇴 준비, 자녀 금융교육을 하나의 WM 흐름으로 연결
- trace와 policy artifact로 금융권 내부통제와 설명 가능성 확보

향후 확장
- 마이데이터, 카드, 보험, 연금, 상담 예약 시스템 연동
- 실제 알림 채널, 가족 동의 UI, 영업점/전문가 상담 handoff
- 장기 메모리 보안 고도화: owner별 암호화, 노출 감사 로그, memory retention policy

주의: 본 MVP는 세무·투자 결정을 확정 제공하지 않고 상담/확인 필요성을 안내합니다.

## 기능명세서 핵심 기능표

- 가족 생애주기 라우팅: 고령 부모, 40~50대 가족 관리자, 성인 자녀, 미성년 자녀의 요청자 맥락에 따라 실행 경로와 안내 방식을 분기
- MemorySecurityGate: private memory는 위험 분석에 활용하되 응답 원문 노출은 소유자 또는 동의 범위로 제한
- 이상거래 탐지: 고령 부모의 고액 이체, 신규 수취인, 문자/링크 유입 등 금융사기 위험 신호를 점수화
- ConsentPrivacyGate: 가족이라도 상세 자산·소비·건강·상속 정보는 기본 비공개로 두고, 동의 범위에 따라 마스킹
- 건강/보험 리스크 분석: 의료비 증가와 보험 보장 공백을 함께 분석해 생활·재무 리스크를 요약
- 은퇴 영향 요약: 부모 부양비가 가족 관리자 은퇴 저축 여력에 미치는 영향을 월 단위 band로 요약
- 상속/증여 준비 점검: 상속세·증여세 확정 계산이 아니라 준비서류, 증여 이력, 동의 범위, 상담 필요성을 triage
- 자녀 금융 코칭: 미성년 자녀 용돈 사용을 교육형 메시지로 전환하고, 성인 자녀 소비내역은 본인 동의 없이는 차단
- Agent trace 및 장기 메모리: 실행 계획, agent별 판단, 정책 적용, reflection memory를 JSON trace로 남겨 설명 가능성 확보