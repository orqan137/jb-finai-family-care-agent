# JB Family Fin Care Agent Frontend

가족 금융 케어 Agent를 시연하기 위한 React/Vite 화면입니다. 백엔드의 `POST /agent/run`을 호출해 페르소나별 응답 카드, LLM 실행 계획, 실행/제외 agent, trace 요약을 보여줍니다.

## 화면 기능

- 요청자 선택: 40대 관리자, 고령 부모, 20대 성인 자녀, 10대 자녀
- 자연어 질의 입력: 비워두면 전체 정기 점검, 입력하면 LLMPlannerAgent가 관련 agent를 선택
- Agent 최종 응답 표시: LLMResponderAgent가 gate 통과 결과만 읽고 작성한 응답
- 기능 카드: 통합 WM, 이상거래 알림, 건강/보험, 상속/증여 준비, 은행원 handoff, 자녀 코칭, 패턴 학습
- 실행 제어 표시: 이번 질의에서 실행된 agent와 제외된 agent
- Trace / JSON 보기: 심사와 시연에서 agent orchestration을 확인하는 영역

## 실행

백엔드를 먼저 실행합니다.

```powershell
cd ../jb-finai-family-care-agent-be
python -m src.app.main --web --port 8000
```

프론트 개발 서버를 실행합니다.

```powershell
cd ../jb-finai-family-care-agent-fe
npm install
npm run dev
```

기본 접속 주소:

```text
http://127.0.0.1:5173
```

Vite proxy는 `/agent/run` 요청을 백엔드 `http://127.0.0.1:8000`으로 전달합니다.
