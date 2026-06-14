# JB FinAI Family Care Agent FE

`우리 가족 안심금융 Agent`의 시연용 React/Vite 프론트엔드입니다.

가족 구성원이 직접 입력한 요청을 백엔드 `POST /agent/run`으로 보내고, LLM 기반 Agent 판단 결과를 화면에서 바로 확인합니다. 화면은 제출 평가 기준의 `판단 → 행동 → 검증/개선` 흐름이 드러나도록 구성했습니다.

## 화면 구성

- 사용자 입력: 40대 가족 관리자, 고령 부모, 20대 성인 자녀, 10대 자녀 페르소나 선택
- AI Agent/모델: Gemma 기반 planner, risk reasoner, responder의 판단 출처 표시
- 백엔드/API: FastAPI `/agent/run` 호출 결과와 실행 agent 목록 표시
- 프라이버시 Gate: 상세 금융정보 노출 여부, 메모리 사용 범위, 비공개 정보 차단 상태 표시
- 상담·알림 Action: 보호자 알림, 담당 은행원 handoff, 다음 행동 표시
- Runtime Store(JSON): persona seed, reflection memory, playbook, skill 상태 표시
- JSON Trace: 시연영상과 검증에 사용할 전체 실행 결과 표시

## 실행

백엔드를 먼저 실행합니다.

```powershell
cd ../jb-finai-family-care-agent-be
python -m src.app.main --web --port 8000
```

프론트엔드를 실행합니다.

```powershell
cd ../jb-finai-family-care-agent-fe
npm install
npm run dev
```

접속 주소:

```text
http://127.0.0.1:5173
```

Vite proxy는 `/agent`, `/health`, `/persona`, `/memory` 요청을 `http://127.0.0.1:8000` 백엔드로 전달합니다.
