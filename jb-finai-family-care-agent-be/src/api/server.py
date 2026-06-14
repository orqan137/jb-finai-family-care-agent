from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from src.api.routes import router


HTML = """<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>우리 가족 안심금융 Agent</title>
  <style>
    :root {
      --bg: #f5f7fb;
      --ink: #172033;
      --muted: #647086;
      --line: #dfe5ef;
      --brand: #0f766e;
      --card: #ffffff;
      --warn: #b45309;
    }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: var(--bg); color: var(--ink); }
    header { padding: 28px 32px 18px; border-bottom: 1px solid var(--line); background: #fff; }
    h1 { margin: 0 0 8px; font-size: 28px; letter-spacing: 0; }
    header p { margin: 0; color: var(--muted); line-height: 1.55; max-width: 960px; }
    main { padding: 24px 32px 40px; max-width: 1280px; margin: 0 auto; }
    .toolbar { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; margin-bottom: 18px; }
    button { border: 0; background: var(--brand); color: white; padding: 10px 14px; border-radius: 7px; font-weight: 700; cursor: pointer; }
    button.secondary { background: #304056; }
    .status { color: var(--muted); }
    .grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
    .card { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 16px; min-height: 132px; }
    .card h2 { margin: 0 0 10px; font-size: 16px; }
    .card p { margin: 0; line-height: 1.55; color: #263244; }
    .tag { display: inline-flex; align-items: center; min-height: 24px; border: 1px solid var(--line); border-radius: 999px; padding: 2px 9px; color: var(--muted); font-size: 12px; margin-bottom: 8px; }
    .wide { grid-column: 1 / -1; }
    .trace { display: grid; gap: 8px; margin-top: 8px; }
    .trace-row { display: grid; grid-template-columns: 80px 100px 220px 1fr; gap: 10px; padding: 10px; border: 1px solid var(--line); border-radius: 7px; background: #fbfcff; font-size: 14px; }
    .agent { font-weight: 700; }
    .plan { margin: 0; padding-left: 20px; color: #263244; line-height: 1.6; }
    .decision { color: var(--warn); font-weight: 700; }
    pre { white-space: pre-wrap; word-break: break-word; background: #0f172a; color: #dbeafe; padding: 14px; border-radius: 8px; max-height: 420px; overflow: auto; }
    @media (max-width: 780px) {
      header, main { padding-left: 18px; padding-right: 18px; }
      .grid { grid-template-columns: 1fr; }
      .trace-row { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header>
    <h1>우리 가족 안심금융 Agent</h1>
    <p>가족 단위 LifeLong WM을 수행하되, 가족 구성원의 상세 자산과 거래는 동의 범위 안에서만 공유합니다. Agent는 생애주기 라우팅, 권한 판정, 위험 탐지, 알림 초안, 장기 기억을 하나의 실행 trace로 남깁니다.</p>
  </header>
  <main>
    <div class="toolbar">
      <input id="queryInput" type="text" placeholder="질의 입력 (비우면 전체 정기 점검) 예: 부모님 계좌 이상거래만 확인해줘"
             style="flex:1; min-width:280px; padding:10px 12px; border:1px solid var(--line); border-radius:7px; font-size:14px;">
      <button id="runBtn">Agent 실행</button>
      <button id="jsonBtn" class="secondary">JSON 보기</button>
      <a href="/docs" target="_blank"><button class="secondary">API Docs</button></a>
      <span id="status" class="status">대기 중</span>
    </div>
    <section class="grid" id="cards"></section>
    <section class="card wide" style="margin-top:14px;">
      <span class="tag">custom lightweight orchestration</span>
      <h2>실행 계획</h2>
      <ol class="plan" id="plan"></ol>
    </section>
    <section class="card wide" style="margin-top:14px;">
      <span class="tag">decision summary</span>
      <h2>이번 실행의 핵심 판단</h2>
      <p id="decision" class="decision"></p>
    </section>
    <section class="card wide" style="margin-top:14px;">
      <span class="tag">agent orchestration trace</span>
      <h2>실행 흐름</h2>
      <div class="trace" id="trace"></div>
    </section>
    <section class="card wide" id="jsonPanel" style="display:none; margin-top:14px;">
      <span class="tag">audit artifact</span>
      <h2>전체 실행 JSON</h2>
      <pre id="json"></pre>
    </section>
  </main>
  <script>
    const statusEl = document.getElementById("status");
    const cardsEl = document.getElementById("cards");
    const traceEl = document.getElementById("trace");
    const planEl = document.getElementById("plan");
    const decisionEl = document.getElementById("decision");
    const jsonPanel = document.getElementById("jsonPanel");
    const jsonEl = document.getElementById("json");
    const cardSpecs = [
      ["Agent 최종 응답", "LLM Responder", "agent_reply"],
      ["LLM 판단", "LLM Planner/Reasoner", "llm_brain"],
      ["통합 WM 요약", "자산/연금/부동산", "family_wm_overview"],
      ["보호자 알림", "이상거래 탐지", "guardian_alert"],
      ["건강/보험 리스크", "이종 데이터 연계", "health_insurance_risk"],
      ["관리자 은퇴 영향", "샌드위치 세대", "manager_wm_summary"],
      ["은행원 Handoff", "상담 이력/영업점 연결", "advisor_handoff"],
      ["20대 생애전환", "자취비/군적금", "young_adult_lifecycle"],
      ["성인 자녀 프라이버시", "동의 기반 공유", "adult_child_privacy"],
      ["10대 자녀 코칭", "적응형 안내", "teen_coaching"],
      ["Reflection Memory", "장기기억 갱신", "reflection"],
      ["패턴 학습", "반복 이상거래 플레이북", "pattern_learning"]
    ];
    function render(result) {
      cardsEl.innerHTML = cardSpecs.map(([title, tag, key]) => `
        <article class="card"><span class="tag">${tag}</span><h2>${title}</h2><p>${result.answer[key] || ""}</p></article>
      `).join("");
      planEl.innerHTML = result.execution_plan.map(step => `<li>${step}</li>`).join("");
      const alert = result.decision_summary.urgent_alerts[0];
      const execution = result.decision_summary.execution || {};
      const executionText = `실행 ${["", ...(execution.executed_agents || [])].join(" ").trim()}` +
        ((execution.skipped_agents || []).length ? ` · 제외 ${execution.skipped_agents.join(", ")}` : "") +
        ` (제어: ${execution.controlled_by || "-"})`;
      decisionEl.textContent = alert
        ? `${alert.subject_id}: ${alert.level} risk, ${alert.reason}, 공유범위 ${alert.privacy_scope} | ${executionText}`
        : `긴급 알림 없음 | ${executionText}`;
      traceEl.innerHTML = result.trace.map(row => `
        <div class="trace-row"><div>${row.id}</div><div>${row.phase}</div><div class="agent">${row.agent}</div><div>${row.action}${row.handoff_to ? " -> " + row.handoff_to : ""}</div></div>
      `).join("");
      jsonEl.textContent = JSON.stringify(result, null, 2);
    }
    async function runAgent() {
      statusEl.textContent = "LLM/정책 Agent 실행 중...";
      const query = document.getElementById("queryInput").value.trim();
      const response = await fetch("/agent/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ requester_id: "admin_01", query: query || null })
      });
      const result = await response.json();
      render(result);
      statusEl.textContent = `완료: ${result.trace.length}개 trace 생성`;
    }
    document.getElementById("runBtn").addEventListener("click", runAgent);
    document.getElementById("jsonBtn").addEventListener("click", () => {
      jsonPanel.style.display = jsonPanel.style.display === "none" ? "block" : "none";
    });
    runAgent();
  </script>
</body>
</html>
"""


def create_app():
    app = FastAPI(
        title="우리 가족 안심금융 Agent API",
        description="Family LifeLong WM Agent orchestration backend for JB Fin:AI Challenge",
        version="0.2.0",
    )
    app.include_router(router)

    @app.get("/", response_class=HTMLResponse, tags=["demo"])
    def demo_page():
        return HTML

    return app
