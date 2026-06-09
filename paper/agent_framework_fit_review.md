# Agent Framework Fit Review

검토 목적: “우리 가족 안심금융 Agent”가 대회 요구사항을 충족할 만큼 Agent 구조를 갖췄는지 확인하고, Hermes/OpenClaw/Letta/LangGraph/AutoGen/CrewAI에서 실제로 가져올 설계 요소를 정리한다.

참고 저장소는 `agents/reference_repos/` 아래에 shallow clone 했고, GitHub 제출물에는 포함하지 않도록 `.gitignore`에 제외했다.

## 1. 결론

현재 MVP는 “완전 자율 금융 전문가”로 주장하면 위험하다. 하지만 **가족 단위 LifeLong WM Agent**로는 충분히 설득력 있다.

조건은 다음과 같다.

- LLM이 모든 판단을 하는 구조가 아니라, 정책/계산/마스킹은 코드 tool이 맡는다.
- Agent는 가족 구성원, 생애주기, 동의 범위, 위험 상황에 따라 전문 agent를 라우팅한다.
- 상속세/증여세는 확정 세액 계산이 아니라 **상속·증여 준비 리스크 triage + 체크리스트 + 전문가 상담 연결**로 둔다.
- 장기 메모리는 “가족 전체 기억”이 아니라 `개인 private memory`, `공유 가능한 summary memory`, `알림/상담 이력`으로 분리한다.

따라서 발표 문장은 이렇게 잡는 것이 안전하다.

> 본 서비스는 세무·투자 결정을 확정 제공하는 시스템이 아니라, 가족 구성원의 동의 범위 안에서 생애주기별 금융 위험을 조기 탐지하고 필요한 상담/행동으로 연결하는 Agent orchestration MVP입니다.

## 2. Hermes에서 가져올 것

Hermes Agent는 단순 챗봇보다 운영형 개인 agent OS에 가깝다.

확인한 구조:

- `run_agent.py`: `AIAgent` 중심 실행 루프
- `model_tools.py`: tool discovery와 function call 처리
- `toolsets.py`: core toolset 정의
- `hermes_state.py`: SQLite 기반 session store와 FTS5 검색
- `tools/`: tool 자동 발견 구조
- `skills/`, `optional-skills/`: 장기 절차 지식
- `plugins/memory`, `plugins/context_engine`, `plugins/kanban`, `plugins/observability`
- `cron/`: 반복 실행
- `gateway/`: Telegram/Discord/Slack 등 외부 채널 연결

우리 MVP에 바로 적용할 요소:

- 고정 실행 루프: `FamilyOrchestrator -> Router -> Tool Agents -> PrivacyGate -> Reflection`
- tool 분리: 이상거래 점수, 은퇴 영향, 보험 리스크, 상속 준비 점검은 LLM이 아니라 Python 함수가 담당
- 장기 메모리: 상담 이력과 선호를 reflection memory로 저장
- 메모리 보안: 분석용 private memory와 응답 노출 memory를 `MemorySecurityGate`에서 분리
- subagent 사고방식: agent별 역할을 작게 유지하고 trace로 연결

이번 해커톤에서 버릴 요소:

- Hermes 전체 프레임워크 도입
- gateway/cron/skill marketplace
- 복잡한 플러그인 시스템
- 자율 skill 생성

2~3일 MVP에서는 복잡도가 이득보다 크다.

## 3. OpenClaw에서 가져올 것

OpenClaw는 Hermes보다 “개인 비서 + 로컬 우선 게이트웨이 + 채널/디바이스 라우팅” 색이 강하다.

확인한 구조:

- `README.md`: local-first gateway, multi-channel inbox, multi-agent routing, tools, skills, cron, security defaults 강조
- `AGENTS.md`: core/plugin/SDK/channel/agent owner boundary와 보안·호환성 규칙이 매우 상세함
- `skills/`: `SKILL.md` 기반 절차 지식 번들
- `extensions/`: provider, channel, memory, browser, device, MCP, diagnostics 등 capability plugin
- `extensions/active-memory`: 대화 전 blocking memory sub-agent를 실행해 관련 기억만 prompt에 주입
- `extensions/memory-core`: memory index, FTS, embedding, temporal decay, session visibility, recall tracking
- `extensions/memory-wiki`: markdown/wiki/Obsidian 스타일 장기 지식 저장과 유지

우리 MVP에 바로 적용할 요소:

- **Local-first control plane**: 실제 배포를 하지 않아도 FastAPI backend를 agent control plane으로 설명할 수 있다.
- **Multi-agent routing**: OpenClaw처럼 채널/세션별 agent를 분리하듯, 우리는 가족 구성원별 requester와 consent scope로 agent 실행 경로를 분리한다.
- **Session isolation**: 가족 관리자, 부모, 성인 자녀, 미성년 자녀 요청을 같은 데이터로 돌리더라도 결과 공개 범위가 달라져야 한다.
- **Security defaults**: 외부 채널 연결보다 먼저 pairing/allowlist/sandbox 같은 안전 기본값을 둔다는 관점은 가족 금융에 그대로 맞다.
- **Active Memory**: 매 응답 전에 무조건 모든 장기기억을 넣지 않고, 제한된 memory sub-agent가 필요한 기억만 찾아 넣는 방식은 우리 `MemoryRouter` 고도화 방향이다.
- **Memory disclosure control**: 기억을 검색한 사실과 기억 원문을 공개하는 것은 별개다. 우리 MVP는 `analysis_memory_ids`와 `response_memory_ids`를 분리한다.
- **Prompt files**: `AGENTS.md`, `SOUL.md`, `TOOLS.md`처럼 역할/성격/도구 설명을 분리하는 방식은 추후 `family_policy.md`, `financial_tools.md`, `persona_memory.md`로 확장 가능하다.

이번 해커톤에서 버릴 요소:

- WhatsApp/Telegram/Slack/Discord 같은 실제 gateway 채널
- companion app, voice wake, live canvas
- plugin marketplace/ClawHub
- memory embedding index와 wiki vault 전체 구현
- nested agent hierarchy

OpenClaw의 Vision 문서도 “heavy orchestration layers”와 “manager-of-managers/nested planner trees”를 기본 구조로 삼지 않는다고 선을 긋는다. 이 점은 우리 결정과 같다. 2~3일 MVP에서는 거대한 agent framework보다 **작고 명시적인 orchestration + trace + privacy gate**가 더 낫다.

## 4. Letta에서 가져올 것

Letta는 장기 메모리 관점이 가장 직접적이다.

확인한 메모리 패턴:

- `CORE_MEMORY`: 현재 대화에 들어오는 핵심 기억
- `archival_memory_insert/search`: 장기 저장과 검색
- `core_memory_append/replace`: 핵심 기억 수정
- `BASE_SLEEPTIME_TOOLS`: 대화 중이 아니라 “수면 시간”에 기억을 정리하는 도구
- `MULTI_AGENT_TOOLS`: agent 간 메시지 전달

우리 MVP 적용:

- 부모님 private memory: 쉬운 설명 선호, 보이스피싱 취약성, 보호자 알림 동의
- 가족 관리자 private memory: 은퇴 저축 민감도, 부모 부양비 걱정
- 성인 자녀 private memory: 소비내역 비공개 선호
- 공유 summary memory: “고위험 알림 발생”, “상담 필요”처럼 상세 정보 없는 가족 단위 기억

핵심은 “기억을 많이 저장”이 아니라 **누구에게 어떤 기억을 보여줄 수 있는지**다.

## 5. LangGraph에서 가져올 것

LangGraph는 장기 실행, 상태, human-in-the-loop, trace에 강하다.

우리 MVP는 LangGraph를 설치하지 않아도 다음 개념을 이미 구현했다.

- 상태 기반 실행: `trace`, `decision_summary`, `artifacts`
- branching: requester가 가족 관리자/부모/성인 자녀/미성년 자녀인지에 따라 공개 범위 변경
- durable execution의 축소판: 실행 결과를 `runtime/`과 reflection memory에 저장 가능
- human-in-the-loop의 축소판: 세무/상담/동의는 최종 자동 실행이 아니라 사람 확인으로 넘김

추후 확장 시 LangGraph로 옮긴다면 node는 현재 agent 함수와 거의 1:1로 대응된다.

## 6. AutoGen에서 가져올 것

AutoGen은 현재 maintenance mode라 새 프로젝트 기반으로 삼기엔 애매하다. 그래도 multi-agent 패턴은 참고 가치가 있다.

적용할 점:

- specialist agent를 tool처럼 호출하는 구조
- agent 간 직접 대화보다 orchestrator가 결과를 모아 최종 판단하는 구조
- 역할별 system message/description을 분명히 하는 방식

주의할 점:

- agent끼리 자유 토론하게 두면 금융/세무 도메인에서는 책임소재와 설명가능성이 흐려진다.
- 우리 MVP에서는 토론형보다 **정책 게이트가 있는 순차 오케스트레이션**이 맞다.

## 7. CrewAI에서 가져올 것

CrewAI는 `Crews`와 `Flows`를 구분한다.

우리 서비스는 “자율적으로 뭐든 하는 Crew”보다 “통제된 Flow 안에서 전문 agent를 호출하는 방식”이 맞다.

적용할 점:

- agent role/goal을 명확히 둔다.
- workflow는 코드가 제어한다.
- agent output은 trace와 artifact로 남긴다.
- 관찰 가능성을 발표 포인트로 삼는다.

## 8. 현재 구현이 감당할 수 있는 범위

감당 가능:

- 가족 구성원별 생애주기 라우팅
- 자산/연금/부동산 통합 요약
- 고령 부모 이상거래 탐지
- 가족 보호자 알림, 단 상세정보 마스킹
- 건강/보험 데이터 기반 생활·재무 리스크 연결
- 부모 부양이 가족 관리자 은퇴 준비에 미치는 영향 요약
- 성인 자녀 소비내역 privacy-by-default
- 미성년 자녀 금융교육 코칭
- 장기 메모리 reflection
- 상속/증여 준비 리스크 triage

감당하면 안 되는 범위:

- 실제 상속세/증여세 확정 계산
- 투자상품 매수/매도 추천
- 보험상품 최종 추천
- 실제 송금 차단/계좌 제어
- 법적 효력이 있는 동의 관리
- 실제 가족관계 분쟁 조정

## 9. 주요 기능 재정의

이번 서비스의 주요 기능은 다음 6개로 정리하는 것이 좋다.

1. **Family LifeStage Router**
   가족 구성원을 고령 부모, 중년 관리자, 성인 자녀, 미성년 자녀로 구분하고 필요한 agent를 호출한다.

2. **Consent Privacy Gate**
   가족이라도 자산/소비/건강/상속 정보는 기본 비공개로 두고, 동의 범위에 따라 `private`, `summary_only`, `alert_only`, `guardian_summary`로 마스킹한다.

3. **Memory Security Gate**
   private memory는 위험 분석에 사용할 수 있지만, 응답에는 소유자이거나 명시 동의된 범위만 노출한다.

4. **Parent Safety Agent**
   고령 부모의 이상거래와 보이스피싱 위험을 감지하고 보호자에게 민감정보를 가린 알림을 만든다.

5. **Family WM Risk Agent**
   자산, 연금, 부동산, 의료비, 보험 공백을 함께 보고 가족 단위 재무 리스크를 요약한다.

6. **Estate Tax Readiness Agent**
   상속세/증여세 계산기가 아니라, 준비서류/증여이력/동의범위/전문 상담 필요성을 점검한다.

7. **Long-term Memory Reflection Agent**
   다음 상담에 재사용할 선호, 위험 이벤트, 공개 범위 이력을 저장한다.

## 10. 발표용 한 줄

> Hermes/OpenClaw/Letta식 장기 메모리와 세션 격리, LangGraph/CrewAI식 통제형 오케스트레이션을 경량 구현해, 가족 구성원별 동의 범위 안에서 생애주기 금융 리스크를 탐지하고 상담/알림/교육 행동으로 연결하는 Family LifeLong WM Agent입니다.
