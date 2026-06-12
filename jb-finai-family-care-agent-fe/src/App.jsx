import { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  Banknote,
  Brain,
  EyeOff,
  FileJson,
  GraduationCap,
  HeartPulse,
  Network,
  Play,
  RefreshCw,
  ShieldCheck,
  UserRoundCheck
} from "lucide-react";

const requesters = [
  { id: "admin_01", label: "40대 관리자" },
  { id: "parent_01", label: "고령 부모" },
  { id: "child_20", label: "20대 자녀" },
  { id: "child_10", label: "10대 자녀" }
];

const cards = [
  { key: "llm_brain", title: "LLM 판단", label: "Planner/Reasoner", icon: Brain },
  { key: "family_wm_overview", title: "통합 WM", label: "자산/연금/부동산", icon: Banknote },
  { key: "guardian_alert", title: "이상거래 알림", label: "고령 부모 보호", icon: AlertTriangle },
  { key: "health_insurance_risk", title: "건강/보험", label: "이종 데이터 연결", icon: HeartPulse },
  { key: "manager_wm_summary", title: "관리자 영향", label: "부양·은퇴 충돌", icon: Network },
  { key: "estate_tax_readiness", title: "상속/증여 준비", label: "사전 점검 리스크", icon: ShieldCheck },
  { key: "advisor_handoff", title: "은행원 Handoff", label: "상담 이력 연결", icon: UserRoundCheck },
  { key: "adult_child_privacy", title: "성인 자녀 보호", label: "동의 전 비공개", icon: EyeOff },
  { key: "teen_coaching", title: "10대 코칭", label: "금융교육 미션", icon: GraduationCap },
  { key: "pattern_learning", title: "패턴 학습", label: "반복 이상거래 플레이북", icon: Brain }
];

function App() {
  const [requesterId, setRequesterId] = useState("admin_01");
  const [query, setQuery] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showJson, setShowJson] = useState(false);
  const [error, setError] = useState("");

  async function runAgent(nextRequester = requesterId, nextQuery = query) {
    setLoading(true);
    setError("");
    try {
      const response = await fetch("/agent/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ requester_id: nextRequester, query: nextQuery.trim() || null })
      });
      if (!response.ok) {
        throw new Error(`API ${response.status}`);
      }
      setResult(await response.json());
    } catch (err) {
      setError(err.message || "Agent 실행 실패");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    runAgent("admin_01");
  }, []);

  const brain = result?.decision_summary?.llm_brain;
  const execution = result?.decision_summary?.execution;
  const advisorRows = result?.decision_summary?.advisor_handoffs ?? [];
  const traceRows = result?.trace ?? [];
  const visibleTrace = useMemo(() => traceRows.slice(0, 8), [traceRows]);

  return (
    <main className="shell">
      <section className="hero">
        <div>
          <p className="eyebrow">JB Fin:AI Challenge · Family LifeLong WM</p>
          <h1>JB Family Fin Care Agent</h1>
          <p className="lead">
            가족 금융 리스크를 함께 돌보되, 민감정보는 개인의 것으로 남긴다.
            LLM이 실행 계획·위험 해석·최종 응답을 맡고, tool과 gate가 계산·마스킹·검증을 고정한다.
          </p>
        </div>
        <div className="heroPanel" aria-label="Agent pipeline summary">
          <Pipeline />
        </div>
      </section>

      <section className="toolbar" aria-label="Agent controls">
        <div className="segments">
          {requesters.map((item) => (
            <button
              key={item.id}
              className={item.id === requesterId ? "segment active" : "segment"}
              onClick={() => {
                setRequesterId(item.id);
                runAgent(item.id);
              }}
            >
              {item.label}
            </button>
          ))}
        </div>
        <input
          className="queryInput"
          type="text"
          value={query}
          placeholder="질의 입력 (비우면 전체 정기 점검) 예: 부모님 계좌 이상거래만 확인해줘"
          onChange={(event) => setQuery(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter" && !loading) runAgent();
          }}
          style={{ flex: 1, minWidth: 260, padding: "10px 12px", borderRadius: 8, border: "1px solid #2a3650", background: "transparent", color: "inherit", fontSize: 14 }}
        />
        <div className="actions">
          <button className="iconButton primary" onClick={() => runAgent()} disabled={loading} title="Agent 실행">
            {loading ? <RefreshCw className="spin" size={18} /> : <Play size={18} />}
            <span>Agent 실행</span>
          </button>
          <button className="iconButton" onClick={() => setShowJson((value) => !value)} title="JSON 보기">
            <FileJson size={18} />
            <span>JSON</span>
          </button>
        </div>
      </section>

      {error && <p className="error">{error}</p>}

      {result?.answer?.agent_reply && (
        <section className="brainBand" style={{ marginBottom: 10 }}>
          <div>
            <span className="label">Agent 최종 응답{result?.query ? ` · "${result.query}"` : ""}</span>
            <h2 style={{ fontSize: 17, lineHeight: 1.5 }}>{result.answer.agent_reply}</h2>
          </div>
        </section>
      )}

      <section className="brainBand">
        <div>
          <span className="label">LLM Brain</span>
          <h2>LLM 판단이 먼저 오고, tool 관찰과 privacy gate가 뒤를 받친다</h2>
        </div>
        <div className="brainStats">
          <Stat label="Planner" value={brain?.planner_source ?? "-"} />
          <Stat label="Risk reasoning" value={brain?.risk_reasoning_source ?? "-"} />
          <Stat label="실행 Agent" value={execution ? `${execution.executed_agents.length}개` : "-"} />
          <Stat label="제외 Agent" value={execution ? `${execution.skipped_agents.length}개` : "-"} />
          <Stat label="Trace" value={traceRows.length ? `${traceRows.length} steps` : "-"} />
        </div>
      </section>

      {execution?.skipped_agents?.length > 0 && (
        <section className="brainBand" style={{ marginTop: 10 }}>
          <div>
            <span className="label">Planner 실행 제어</span>
            <h2 style={{ fontSize: 16 }}>
              이번 질의에서 LLM이 실행: {execution.executed_agents.join(", ")} / 제외: {execution.skipped_agents.join(", ")}
            </h2>
          </div>
        </section>
      )}

      <section className="cardGrid">
        {cards.map(({ key, title, label, icon: Icon }) => (
          <article className="infoCard" key={key}>
            <div className="cardHead">
              <Icon size={20} />
              <span>{label}</span>
            </div>
            <h3>{title}</h3>
            <p>{result?.answer?.[key] ?? "Agent 실행 대기 중"}</p>
          </article>
        ))}
      </section>

      <section className="split">
        <article className="panel">
          <div className="sectionTitle">
            <ShieldCheck size={20} />
            <h2>상담 Handoff 공개 범위</h2>
          </div>
          <div className="advisorTable">
            {advisorRows.map((row) => (
              <div className="advisorRow" key={row.subject_id}>
                <span>{row.subject_id}</span>
                <strong>{row.visible ? row.advisor : "비공개"}</strong>
                <em>{row.scope}</em>
                <p>{row.next_action}</p>
              </div>
            ))}
          </div>
        </article>

        <article className="panel">
          <div className="sectionTitle">
            <Network size={20} />
            <h2>Agent Trace</h2>
          </div>
          <div className="traceList">
            {visibleTrace.map((row) => (
              <div className="traceItem" key={row.id}>
                <span>{row.id}</span>
                <strong>{row.agent}</strong>
                <p>{row.action}{row.handoff_to ? ` → ${row.handoff_to}` : ""}</p>
              </div>
            ))}
          </div>
        </article>
      </section>

      {showJson && (
        <section className="jsonPanel">
          <pre>{JSON.stringify(result, null, 2)}</pre>
        </section>
      )}
    </main>
  );
}

function Pipeline() {
  const steps = ["LLM Planner", "Memory Gate", "Tool Agents", "Privacy Gate", "LLM Responder"];
  return (
    <div className="pipeline">
      {steps.map((step) => (
        <div className="pipeStep" key={step}>{step}</div>
      ))}
    </div>
  );
}

function Stat({ label, value }) {
  return (
    <div className="stat">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

export default App;
