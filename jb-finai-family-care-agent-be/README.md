# 우리 가족 안심금융 Agent Backend

JB금융그룹 Fin:AI Challenge 지정주제 1, LifeLong WM AI Agent를 가족 단위로 확장한 FastAPI 백엔드입니다.

요청자 맥락을 Gemma Planner가 읽고 실행 우선순위를 정한 뒤, 금융 tool과 privacy gate를 거쳐 카드 응답과 trace를 반환합니다.

- `FamilyOrchestrator`: 전체 실행 계획 수립
- `LifeStageRouter`: 청소년, 청년, 중년 관리자, 고령 부모별 라우팅
- `GemmaPlannerAgent`: 요청자 맥락과 이벤트를 보고 실행 우선순위 판단
- `MemoryRouter`: 장기 메모리 검색
- `MemorySecurityGate`: 분석용 메모리와 응답 노출 메모리 분리
- 전문 서브에이전트: WM 요약, 이상거래, 건강/보험 리스크, 은퇴 영향, 은행원 handoff, 자녀 코칭
- `GemmaRiskReasoningAgent`: tool 관찰값을 읽고 위험 해석과 다음 행동 판단
- `ConsentPrivacyGate`: 가족 간 자산/소비/상담 정보 접근 범위 판정
- `ReflectionAgent`: 다음 상담에 쓸 실행 기억 저장

## 구조

```text
jb-finai-family-care-agent-be/
  src/
    app/       # CLI/FastAPI 실행 진입점
    api/       # FastAPI app, routes, schemas
    agents/    # Family WM agent orchestration
    tools/     # 금융 계산/분석 도구
    core/      # 설정, 데이터 저장소, 정책, LLM client, trace
  data/
    demo_data.json
    personas/
      nvidia_persona_family_balanced_seeds.json
  runtime/
    memory_runtime.json
```

루트 `data/`는 대회 원본 자료와 외부 수집 원본입니다. 백엔드 실행 데이터는 `jb-finai-family-care-agent-be/data/`에 둡니다.

## 설치

```powershell
& 'C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pip install -r requirements.txt
```

## 실행

CLI:

```powershell
& 'C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m src.app.main
```

FastAPI 서버:

```powershell
& 'C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m src.app.main --web --port 8000
```

또는:

```powershell
& 'C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m uvicorn src.app.main:app --host 127.0.0.1 --port 8000
```

## URL

```text
Demo UI:       http://127.0.0.1:8000
Swagger Docs:  http://127.0.0.1:8000/docs
OpenAPI JSON:  http://127.0.0.1:8000/openapi.json
```

## API

```text
GET  /health
POST /agent/run
GET  /persona/summary
GET  /memory/reflections
```

하위호환을 위해 `POST /api/run`도 열어두었습니다.

## 대회 요구사항 매핑

| 대회 예시 | 구현 |
| --- | --- |
| 자산, 연금, 부동산 통합 분석 | `FamilyWMInsightAgent` |
| 이상거래 탐지 및 가족/보호자 알림 | `ParentSafetyAgent` + `ConsentPrivacyGate` |
| 건강, 보험 등 이종 데이터 연계 | `HealthInsuranceRiskAgent` |
| 사용자 특성별 적응형 안내 | `LifeStageRouter` + 생애주기별 메시지 |
| 상담/영업점 연결 | `BankAdvisorHandoffAgent` + 상담 이력 공개 정책 |
| Agent orchestration | `GemmaPlannerAgent`, `GemmaRiskReasoningAgent`, `orchestrate()`, `trace` |
| 장기 메모리 | `ReflectionAgent` + `runtime/memory_runtime.json` |

## LLM

기본값은 임시 Gemma/vLLM 호환 서버입니다.

```text
GEMMA_BASE_URL=http://113.198.66.78:13127/v1
GEMMA_MODEL=google/gemma-4-E2B-it
```

Gemma는 두 위치에서 판단에 참여합니다.

- `GemmaPlannerAgent`: 요청자, 가족 구성원, 이벤트, memory tag를 보고 실행 우선순위와 커뮤니케이션 전략을 결정
- `GemmaRiskReasoningAgent`: fraud score와 policy 관찰값을 읽고 위험 해석, 알림 대상, 다음 행동을 결정

계산과 제한은 별도로 고정합니다. 이상거래 점수, 은퇴 영향, 보험/상속 준비 점검은 Python tool이 계산하고, 권한 판정과 마스킹은 `ConsentPrivacyGate`와 `MemorySecurityGate`가 강제합니다.
