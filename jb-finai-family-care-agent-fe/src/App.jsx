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
  { key: "llm_brain", title: "Gemma 판단", label: "Planner/Reasoner", icon: Brain },
  { key: "family_wm_overview", title: "통합 WM", label: "자산/연금/부동산", icon: Banknote },
  { key: "guardian_alert", title: "이상거래 알림", label: "고령 부모 보호", icon: AlertTriangle },
  { key: "health_insurance_risk", title: "건강/보험", label: "이종 데이터 연결", icon: HeartPulse },
  { key: "manager_wm_summary", title: "관리자 영향", label: "부양·은퇴 충돌", icon: Network },
  { key: "advisor_handoff", title: "은행원 Handoff", label: "상담 이력 연결", icon: UserRoundCheck },
  { key: "adult_child_privacy", title: "성인 자녀 보호", label: "동의 전 비공개", icon: EyeOff },
  { key: "teen_coaching", title: "10대 코칭", label: "금융교육 미션", icon: GraduationCap }
];

function App() {
  const [requesterId, setRequesterId] = useState("admin_01");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showJson, setShowJson] = useState(false);
  const [error, setError] = useState("");

  async function runAgent(nextRequester = requesterId) {
    setLoading(true);
    setError("");
    try {
      const response = await fetch("/agent/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ requester_id: nextRequester })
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
            Gemma가 실행 우선순위와 위험 해석을 맡고, tool과 gate가 계산·마스킹·검증을 고정한다.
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

      <section className="brainBand">
        <div>
          <span className="label">LLM Brain</span>
          <h2>Gemma 판단이 먼저 오고, tool 관찰과 privacy gate가 뒤를 받친다</h2>
        </div>
        <div className="brainStats">
          <Stat label="Planner" value={brain?.planner_source ?? "-"} />
          <Stat label="Risk reasoning" value={brain?.risk_reasoning_source ?? "-"} />
          <Stat label="Trace" value={traceRows.length ? `${traceRows.length} steps` : "-"} />
        </div>
      </section>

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
  const steps = ["Gemma Planner", "Memory Gate", "Tool Agents", "Privacy Gate", "Trace"];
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
