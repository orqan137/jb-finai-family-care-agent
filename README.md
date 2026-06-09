# 우리 가족 안심금융 Agent

JB금융그룹 Fin:AI Challenge 지정주제 1, **LifeLong WM AI Agent**를 가족 단위로 확장한 MVP입니다.

40~50대 가족 관리자가 고령 부모와 10~20대 자녀의 금융 리스크를 함께 살피되, 가족 구성원의 상세 자산과 소비 정보는 동의 범위 안에서만 공유합니다. 단순 가계부가 아니라 **생애주기 라우팅, 프라이버시 게이트, 이상거래 탐지, 건강/보험 리스크, 전담 은행원 handoff, 장기 메모리**를 갖춘 Agent orchestration 서비스입니다.

## 왜 가족 단위인가

기존 자산관리 서비스는 개인의 자산 증식에 집중하는 경우가 많습니다. 하지만 실제 중장년층은 본인 은퇴 준비, 고령 부모의 의료비와 금융사기, 자녀의 금융 습관을 동시에 관리합니다.

문제는 가족 금융 관리가 필요하다고 해서 모든 정보를 가족에게 공개할 수는 없다는 점입니다.

- 고령 부모: 사기 알림은 필요하지만 상세 계좌/수취인은 보호되어야 함
- 성인 자녀: 부모라도 상세 소비내역을 볼 수 없어야 함
- 미성년 자녀: 보호자 요약과 금융교육은 필요함
- 가족 관리자: 가족 전체 리스크를 보되, 프라이버시를 침해하지 않아야 함

이 MVP는 이 긴장을 서비스 구조 자체에 넣었습니다.

## 4대 원칙

1. **프라이버시 우선**: 가족이라도 상세 자산/소비 정보는 기본 비공개
2. **Agent trace**: 판단, 행동, 정책 적용, 메모리 갱신을 모두 trace로 남김
3. **LLM 보조 사용**: 위험 판단과 권한 판정은 코드 정책이 담당하고, LLM은 문구 생성 보조만 수행
4. **시연 안정성**: 외부 LLM이 실패해도 fallback 메시지로 데모가 동작

## 아키텍처

```text
사용자 / Demo UI
  ↓
FastAPI Backend
  ↓
FamilyOrchestrator
  ↓
LifeStageRouter
  ↓
MemoryRouter
  ↓
MemorySecurityGate
  ↓
전문 Agent들
  - FamilyWMInsightAgent
  - ParentSafetyAgent
  - HealthInsuranceRiskAgent
  - ManagerWMImpactAgent
  - EstateTaxReadinessAgent
  - BankAdvisorHandoffAgent
  - ChildFinanceCoachAgent
  ↓
ConsentPrivacyGate
  ↓
Gemma/vLLM 문구 생성 보조 + fallback
  ↓
응답 카드 + JSON trace + reflection memory
```

프레임워크는 직접 사용하지 않습니다. LangGraph, AutoGen, ReAct, Reflexion, MemGPT류의 설계 패턴을 참고해 `custom_lightweight_orchestration`으로 구현했습니다.

## Agent 구성

| Agent | 역할 |
| --- | --- |
| `FamilyOrchestrator` | 전체 실행 계획 수립 |
| `LifeStageRouter` | 청소년, 청년, 중년 관리자, 고령 부모별 처리 경로 결정 |
| `MemoryRouter` | 장기 메모리 검색 |
| `MemorySecurityGate` | 분석용 장기 메모리와 응답 노출 메모리 분리 |
| `FamilyWMInsightAgent` | 자산, 연금, 부동산 통합 요약 |
| `ParentSafetyAgent` | 고령 부모 이상거래 탐지 |
| `HealthInsuranceRiskAgent` | 건강/보험 데이터를 재무 리스크로 연결 |
| `ManagerWMImpactAgent` | 부모 부양이 관리자 은퇴 준비에 미치는 영향 요약 |
| `EstateTaxReadinessAgent` | 상속/증여 확정 세액이 아니라 준비 리스크와 상담 필요성 점검 |
| `BankAdvisorHandoffAgent` | 구성원별 전담 은행원과 최근 상담 이력을 동의 범위 안에서 연결 |
| `ChildFinanceCoachAgent` | 미성년 자녀 용돈 코칭 |
| `ConsentPrivacyGate` | 가족 간 정보 공유 범위 판정 및 마스킹 |
| `ReflectionAgent` | 실행 결과를 장기 메모리로 저장 |

## 주요 기능

| 기능 | 구현 |
| --- | --- |
| 자산/연금/부동산 통합 분석 | 가족 전체 WM 요약 생성 |
| 이상거래 탐지 | 낯선 수취인, 고액, 문자 링크 유입 탐지 |
| 보호자 알림 | 민감정보를 마스킹한 알림 생성 |
| 건강/보험 연계 | 의료비 증가와 보험 공백을 함께 분석 |
| 상속/증여 준비 점검 | 세액 확정 계산이 아니라 준비서류, 증여 이력, 상담 필요성 triage |
| 은행원 배정/상담 이력 | 고령 부모, 중년 관리자, 멀리 떨어진 20대 자녀, 미성년 자녀별 전담 상담원과 다음 행동 연결 |
| 사용자별 적응형 안내 | 생애주기별 개입 방식 분리 |
| 가족 프라이버시 | 성인 자녀 상세 소비내역 차단 |
| 메모리 보안 | private memory는 분석에만 쓰고 원문 노출은 소유자에게만 허용 |
| 장기 메모리 | reflection memory 저장 |
| 검증 가능성 | `execution_plan`, `decision_summary`, `trace` 노출 |

## 빠른 실행

```powershell
cd jb-hack-be
& 'C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pip install -r requirements.txt
& 'C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m src.app.main --web --port 8000
```

접속:

```text
Demo UI:      http://127.0.0.1:8000
Swagger Docs: http://127.0.0.1:8000/docs
```

CLI 실행:

```powershell
cd jb-hack-be
& 'C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m src.app.main --no-save
```

## API

```text
GET  /health
POST /agent/run
GET  /persona/summary
GET  /memory/reflections
```

예시:

```json
{
  "requester_id": "admin_01"
}
```

주요 requester:

| ID | 페르소나 |
| --- | --- |
| `admin_01` | 40대 가족 관리자 |
| `parent_01` | 고령 부모 |
| `child_20` | 성인 자녀 |
| `child_10` | 미성년 자녀 |

상담 handoff 페르소나는 일부러 작게 유지합니다.

| 대상 | 전담 상담원 | 공개 정책 |
| --- | --- | --- |
| 고령 부모 | 고령 고객 금융사기 예방 상담원 | 보호자에게 상담 주제/다음 행동만 요약 |
| 40대 관리자 | 패밀리WM 상담원 | 본인 상담과 가족 리스크 조율 |
| 20대 자녀 | 디지털 청년 상담원 | 본인 동의 전 부모에게 비공개 |
| 10대 자녀 | 금융교육/디지털 상담원 | 보호자에게 교육 미션 결과만 요약 |

## 페르소나별 테스트

```powershell
cd jb-hack-be
& 'C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m unittest tests.test_persona_orchestration
```

테스트하는 내용:

- 가족 관리자는 고령 부모 이상거래를 받되 금액/수취인은 마스킹됨
- 고령 부모 본인은 자기 의심거래 상세를 볼 수 있음
- 성인 자녀 본인은 자기 소비내역 접근 가능
- 가족 관리자는 성인 자녀 상세 소비내역 접근 불가
- 가족 관리자는 성인 자녀 상담 이력도 본인 동의 전 접근 불가
- 고령 부모/미성년 자녀 상담은 보호자에게 상담 주제와 다음 행동만 요약됨
- 미성년 자녀는 본인 용돈 코칭을 받을 수 있음
- 모든 페르소나 실행에서 agent graph, execution plan, trace가 유지됨

## 데이터

대회에서 별도 데이터는 제공되지 않습니다. 이 MVP는 다음 구성을 사용합니다.

- 공개 persona seed: NVIDIA Nemotron-Personas-Korea 기반 가상 인물 seed
- 합성 금융 데이터: 가족 구성원, 거래, 자산, 보험, 건강 이벤트, 은행원 배정, 상담 이력
- 실제 개인정보 없음

주의: persona 데이터는 인물 배경용이며 실제 금융 데이터가 아닙니다. 제안서에는 **공개 persona 데이터 기반 가상 가족 생성 + 합성 금융 이벤트 기반 Agent 시연**으로 표현합니다.

## 폴더 구조

```text
jb-hack-be/
  src/
    app/       # CLI/FastAPI 실행 진입점
    api/       # routes, schemas, demo server
    agents/    # agent orchestration
    core/      # config, policy, LLM client, data store, trace
    tools/     # 금융 계산/분석 도구
  data/
    demo_data.json
    personas/
  tests/
  runtime/

paper/         # 조사, 제출 전략, 보고서 초안
scripts/       # HuggingFace 데이터 수집 스크립트
data/          # 대회 원본 자료와 외부 수집 원본
```

## 제출 산출물

예선 제출 중심은 배포 URL이 아니라 PDF와 시연영상입니다.

- MVP 제안서 PDF
- 기능명세서 PDF
- 시연영상, 5분 이내, 100MB 이하

보고서 작성 가이드는 [paper/submission_strategy.md](paper/submission_strategy.md)에 정리되어 있습니다.

## GitHub 준비

민감정보와 대용량 원본은 `.gitignore`로 제외합니다.

- `.env`
- `__pycache__`
- runtime 산출물
- HuggingFace 원본 수집 데이터
- 대회 양식 원본 파일
- PDF 논문 원본

Git 초기화 예시:

```powershell
git init
git branch -M main
git add .
git status --short
```

원격 저장소를 만든 뒤:

```powershell
git remote add origin <YOUR_GITHUB_REPO_URL>
git commit -m "Prepare Family LifeLong WM Agent MVP"
git push -u origin main
```

## 현재 상태

- FastAPI 백엔드 구현 완료
- 로컬 Gemma/vLLM 호환 endpoint 연동
- fallback 메시지 적용
- 페르소나 seed 수집 완료
- agent orchestration trace 구현
- 페르소나별 unittest 추가
- 제출 전략 문서 작성 완료

## 향후 확장

- 실제 마이데이터/카드/보험/연금 데이터 연동
- 가족 구성원별 동의 설정 UI
- 실제 알림 채널 연동
- 실제 예약 시스템/영업점 알림 연동
- 리스크 판단 평가셋 구축
- 본선용 프론트엔드 고도화
