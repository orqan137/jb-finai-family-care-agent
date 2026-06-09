# 우리 가족 안심금융 Agent Backend

JB금융그룹 Fin:AI Challenge 지정주제 1, LifeLong WM AI Agent를 가족 단위로 확장한 FastAPI MVP입니다.

이 백엔드는 LangGraph, AutoGen, CrewAI 같은 프레임워크를 직접 쓰지 않습니다. 대신 그 구조에서 필요한 핵심만 가볍게 구현합니다.

- `FamilyOrchestrator`: 전체 실행 계획 수립
- `LifeStageRouter`: 청소년, 청년, 중년 관리자, 고령 부모별 라우팅
- `ConsentPrivacyGate`: 가족 간 자산/소비 정보 접근 범위 판정
- `MemoryRouter`: 장기 메모리 검색
- 전문 서브에이전트: WM 요약, 이상거래, 건강/보험 리스크, 은퇴 영향, 은행원 handoff, 자녀 코칭
- `ReflectionAgent`: 다음 상담에 쓸 실행 기억 저장

## 구조

```text
jb-hack-be/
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

루트 `data/`는 대회 원본 자료와 외부 수집 원본입니다. 백엔드 실행 데이터는 `jb-hack-be/data/`에 둡니다.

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
| Agent orchestration | `orchestrate()` + `agent_graph` + `trace` |
| 장기 메모리 | `ReflectionAgent` + `runtime/memory_runtime.json` |

## LLM

기본값은 임시 Gemma/vLLM 호환 서버입니다.

```text
GEMMA_BASE_URL=http://113.198.66.78:13127/v1
GEMMA_MODEL=google/gemma-4-E2B-it
```

LLM은 알림 문구 생성 보조만 담당합니다. 위험 판단, 권한 판정, 마스킹은 코드 정책이 담당합니다.
