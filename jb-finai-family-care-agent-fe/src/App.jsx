import { useEffect, useMemo, useRef, useState } from "react";
import {
  AlertTriangle,
  Banknote,
  Brain,
  CheckCircle2,
  ClipboardList,
  Database,
  EyeOff,
  FileJson,
  GitBranch,
  History,
  LockKeyhole,
  Network,
  Play,
  RefreshCw,
  ShieldCheck,
  UserRoundCheck,
  Users,
} from "lucide-react";

const DEFAULT_QUERY =
  "할아버지가 보이스피싱 의심 거래를 가족에게 자세히 알리고 싶지 않을 때, 동의 범위 안에서 은행 상담과 보호자 알림까지 정리해줘.";

const REQUESTERS = [
  {
    id: "admin_01",
    name: "40대 가족 관리자",
    role: "부모 부양과 자녀 관리를 함께 맡은 컨트롤타워",
  },
  {
    id: "parent_01",
    name: "고령 부모",
    role: "실수를 들키고 싶지 않지만 은행 도움은 필요한 사용자",
  },
  {
    id: "child_20",
    name: "20대 성인 자녀",
    role: "월세·공과금·군적금·전역 목돈을 따로 관리하는 사용자",
  },
  {
    id: "child_10",
    name: "10대 자녀",
    role: "용돈과 소비습관 코칭이 필요한 미성년 사용자",
  },
];

const SCENARIOS = [
  "부모님 계좌에서 보이스피싱 의심 거래가 생겼는데 가족에게 금액은 숨기고 은행원 상담만 연결해줘.",
  "20대 자녀의 월세, 공과금, 아르바이트 수입, 군적금 만기금을 고려해서 위험과 다음 행동을 정리해줘.",
  "성인 자녀가 상세 소비내역은 숨기고 싶어 한다. 그래도 꼭 필요한 위험 신호와 상담 경로만 알려줘.",
  "부모님 부동산, 연금, 보험, 상속/증여 준비 리스크를 가족 프라이버시를 지키면서 점검해줘.",
  "10대 자녀에게 카드 과소비 위험을 무섭지 않게 설명하고 보호자에게는 필요한 알림만 만들어줘.",
];

const ANSWER_CARDS = [
  ["agent_reply", "Agent 최종 응답", "LLMResponderAgent", Brain],
  ["guardian_alert", "이상거래·보호자 알림", "ParentSafetyAgent", AlertTriangle],
  ["advisor_handoff", "은행원 상담 연결", "BankAdvisorHandoffAgent", UserRoundCheck],
  ["adult_child_privacy", "성인 자녀 프라이버시", "ConsentPrivacyGate", EyeOff],
  ["young_adult_lifecycle", "20대 생애전환", "YoungAdultLifecycleAgent", Banknote],
  ["estate_tax_readiness", "상속·증여 준비", "EstateTaxReadinessAgent", ClipboardList],
  ["family_wm_overview", "가족 통합 WM", "FamilyWMInsightAgent", Users],
  ["health_insurance_risk", "건강·보험 리스크", "HealthInsuranceRiskAgent", ShieldCheck],
  ["manager_wm_summary", "중년 관리자 영향", "ManagerWMImpactAgent", GitBranch],
  ["teen_coaching", "10대 금융 코칭", "ChildFinanceCoachAgent", CheckCircle2],
  ["pattern_learning", "패턴 학습", "PlaybookMemory", Database],
  ["reflection", "장기 메모리 반영", "ReflectionAgent", History],
];

const ARTIFACT_TO_AGENT = {
  family_overview: "FamilyWMInsightAgent",
  parent_alert: "ParentSafetyAgent",
  health_insurance: "HealthInsuranceRiskAgent",
  wm_impact: "ManagerWMImpactAgent",
  estate_tax: "EstateTaxReadinessAgent",
  advisor_handoffs: "BankAdvisorHandoffAgent",
  young_adult_lifecycle: "YoungAdultLifecycleAgent",
  child_coach: "ChildFinanceCoachAgent",
};

const PROCESS_STAGES = [
  {
    title: "사용자 입력",
    icon: Users,
    accent: "blue",
    getValue: (ctx) => ctx.requesterName,
    getMeta: (ctx) => ctx.query,
  },
  {
    title: "AI Agent/모델",
    icon: Brain,
    accent: "violet",
    getValue: (ctx) => ctx.planner,
    getMeta: (ctx) => ctx.model,
  },
  {
    title: "백엔드/API",
    icon: Network,
    accent: "teal",
    getValue: () => "POST /agent/run",
    getMeta: (ctx) => `${ctx.executedCount}개 agent 실행`,
  },
  {
    title: "프라이버시 Gate",
    icon: LockKeyhole,
    accent: "amber",
    getValue: (ctx) => ctx.privacyScope,
    getMeta: (ctx) => `응답 노출 메모리 ${ctx.responseMemoryCount}개`,
  },
  {
    title: "상담·알림 Action",
    icon: UserRoundCheck,
    accent: "green",
    getValue: (ctx) => `${ctx.handoffCount}건 handoff`,
    getMeta: (ctx) => ctx.alertLevel,
  },
  {
    title: "Runtime Store",
    icon: Database,
    accent: "slate",
    getValue: (ctx) => `${ctx.traceCount}개 trace`,
    getMeta: (ctx) => ctx.runtimeMeta,
  },
];

function asText(value, fallback = "-") {
  if (value === null || value === undefined || value === "") return fallback;
  if (typeof value === "string") return value;
  if (Array.isArray(value)) return value.map((item) => asText(item)).join(", ");
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

function shortText(value, length = 90) {
  const text = asText(value, "-");
  return text.length > length ? `${text.slice(0, length)}...` : text;
}

function normalizeExecution(payload, summary) {
  if (!payload) {
    return { executed_agents: [], skipped_agents: [], controlled_by: "-" };
  }

  const direct = summary.execution || payload?.artifacts?.execution;
  if (direct?.executed_agents || direct?.skipped_agents) {
    return {
      executed_agents: direct.executed_agents || [],
      skipped_agents: direct.skipped_agents || [],
      controlled_by: direct.controlled_by || "LLMPlannerAgent",
    };
  }

  const artifacts = payload?.artifacts || {};
  const executed = Object.entries(ARTIFACT_TO_AGENT)
    .filter(([key]) => Boolean(artifacts[key]))
    .map(([, agent]) => agent);
  const skipped = Object.values(ARTIFACT_TO_AGENT).filter((agent) => !executed.includes(agent));
  return {
    executed_agents: executed,
    skipped_agents: skipped,
    controlled_by: summary.llm_brain?.planner_source === "llm" ? "LLMPlannerAgent" : "fallback_or_full_run",
  };
}

function App() {
  const [requesterId, setRequesterId] = useState("admin_01");
  const [query, setQuery] = useState(DEFAULT_QUERY);
  const [result, setResult] = useState(null);
  const [runtime, setRuntime] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [showJson, setShowJson] = useState(true);
  const booted = useRef(false);

  const requester = useMemo(
    () => REQUESTERS.find((item) => item.id === requesterId) || REQUESTERS[0],
    [requesterId],
  );

  async function readJson(path) {
    const response = await fetch(path);
    if (!response.ok) throw new Error(`${path} ${response.status}`);
    return response.json();
  }

  async function loadRuntime() {
    try {
      const [persona, reflections, playbooks, skills] = await Promise.all([
        readJson("/persona/summary"),
        readJson("/memory/reflections"),
        readJson("/memory/playbooks"),
        readJson("/memory/skills"),
      ]);
      setRuntime({ persona, reflections, playbooks, skills });
    } catch (err) {
      setRuntime({ error: err.message });
    }
  }

  async function runAgent(nextQuery = query, nextRequesterId = requesterId) {
    setLoading(true);
    setError("");
    try {
      const response = await fetch("/agent/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          requester_id: nextRequesterId,
          query: nextQuery.trim() || null,
        }),
      });
      if (!response.ok) {
        const body = await response.text();
        throw new Error(body || `agent/run ${response.status}`);
      }
      const payload = await response.json();
      setResult(payload);
      await loadRuntime();
    } catch (err) {
      setError(err.message || "Agent 실행 중 오류가 발생했습니다.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (booted.current) return;
    booted.current = true;
    runAgent(DEFAULT_QUERY, "admin_01");
  }, []);

  const summary = result?.decision_summary || {};
  const execution = normalizeExecution(result, summary);
  const brain = summary.llm_brain || {};
  const memory = summary.memory_security || result?.memory_security || {};
  const advisorRows = summary.advisor_handoffs || [];
  const urgent = summary.urgent_alerts?.[0];
  const trace = result?.trace || [];
  const answer = result?.answer || {};
  const runtimeMeta = runtime?.error
    ? "연결 대기"
    : `persona ${runtime?.persona?.seed_count || 0} · memory ${
        runtime?.reflections?.reflections?.length || 0
      } · playbook ${runtime?.playbooks?.playbooks?.length || 0}`;

  const context = {
    requesterName: requester.name,
    query: shortText(result?.query || query, 78),
    planner: `planner ${brain.planner_source || "대기"}`,
    model: result ? `${result.model} / ${result.agent_framework}` : "Gemma 연결 대기",
    executedCount: execution.executed_agents?.length || 0,
    privacyScope: memory.scope || memory.policy_scope || "gate 대기",
    responseMemoryCount: memory.response_memory_ids?.length || 0,
    handoffCount: advisorRows.length,
    alertLevel: urgent ? `${urgent.level} · ${urgent.subject_id}` : "긴급 알림 없음",
    traceCount: trace.length,
    runtimeMeta,
  };

  const activeAgents = new Set(execution.executed_agents || []);
  const skippedAgents = new Set(execution.skipped_agents || []);

  return (
    <main className="appShell">
      <section className="controlSurface">
        <div className="serviceIntro">
          <div className="productMark">
            <ShieldCheck size={22} />
            <span>우리 가족 안심금융 Agent</span>
          </div>
          <h1>가족에게 다 말하지 않아도, 위험은 혼자 떠안지 않게.</h1>
          <p>
            고령 부모와 성인 자녀의 상세 금융정보는 가리고, Agent가 위험 판단과 은행 상담 연결을
            대신 진행하는 가족 단위 LifeLong WM 시연 화면입니다.
          </p>
          <div className="statusStrip" aria-live="polite">
            <span className={loading ? "dot busy" : "dot"} />
            <strong>{loading ? "Agent 실행 중" : result ? "Agent 실행 완료" : "실행 대기"}</strong>
            <span>{result ? `${trace.length}개 trace · ${context.executedCount}개 agent` : "FastAPI 연결 필요"}</span>
          </div>
        </div>

        <div className="requestConsole">
          <div className="consoleHeader">
            <span>시연 입력</span>
            <button className="ghostButton" type="button" onClick={loadRuntime}>
              <RefreshCw size={16} />
              Store
            </button>
          </div>

          <div className="requesterGrid" role="tablist" aria-label="요청자 선택">
            {REQUESTERS.map((item) => (
              <button
                className={`requesterButton ${requesterId === item.id ? "active" : ""}`}
                key={item.id}
                type="button"
                onClick={() => setRequesterId(item.id)}
                title={item.role}
              >
                <span>{item.name}</span>
                <small>{item.id}</small>
              </button>
            ))}
          </div>

          <label className="queryBox">
            <span>요청 문장</span>
            <textarea value={query} onChange={(event) => setQuery(event.target.value)} rows={4} />
          </label>

          <div className="scenarioRail">
            {SCENARIOS.map((item) => (
              <button
                key={item}
                type="button"
                className="scenarioButton"
                onClick={() => {
                  setQuery(item);
                  runAgent(item, requesterId);
                }}
              >
                {shortText(item, 42)}
              </button>
            ))}
          </div>

          <div className="runRow">
            <button className="runButton" type="button" onClick={() => runAgent()} disabled={loading}>
              {loading ? <RefreshCw className="spin" size={18} /> : <Play size={18} />}
              Agent 실행
            </button>
            <button className="jsonButton" type="button" onClick={() => setShowJson((value) => !value)}>
              <FileJson size={18} />
              JSON
            </button>
          </div>
          {error ? <div className="errorBanner">{error}</div> : null}
        </div>
      </section>

      <section className="pipelineSection" aria-label="서비스 파이프라인">
        <div className="sectionHeading">
          <span>Live Pipeline</span>
          <h2>사용자 입력에서 Agent 판단, 상담 액션, JSON 기록까지</h2>
        </div>
        <div className="pipelineGrid">
          {PROCESS_STAGES.map((stage, index) => {
            const Icon = stage.icon;
            return (
              <article className={`pipelineStep ${stage.accent}`} key={stage.title}>
                <div className="stepIndex">{index + 1}</div>
                <Icon size={22} />
                <h3>{stage.title}</h3>
                <strong>{stage.getValue(context)}</strong>
                <p>{stage.getMeta(context)}</p>
              </article>
            );
          })}
        </div>
      </section>

      <section className="decisionGrid">
        <article className="decisionPanel large">
          <div className="panelTopline">
            <Brain size={19} />
            <span>판단</span>
          </div>
          <h2>{answer.agent_reply || "Agent 응답을 기다리는 중입니다."}</h2>
          <div className="metricGrid">
            <div>
              <span>Planner</span>
              <strong>{brain.planner_source || "-"}</strong>
            </div>
            <div>
              <span>Risk Reasoner</span>
              <strong>{brain.risk_reasoning_source || "-"}</strong>
            </div>
            <div>
              <span>Responder</span>
              <strong>{brain.responder_source || "-"}</strong>
            </div>
            <div>
              <span>Control</span>
              <strong>{execution.controlled_by || "-"}</strong>
            </div>
          </div>
        </article>

        <article className="decisionPanel">
          <div className="panelTopline">
            <LockKeyhole size={19} />
            <span>프라이버시 절충</span>
          </div>
          <h3>{context.privacyScope}</h3>
          <p>{summary.privacy_blocks?.[0]?.reason || answer.adult_child_privacy || "동의 범위 판정 대기"}</p>
          <dl className="compactFacts">
            <div>
              <dt>분석 메모리</dt>
              <dd>{memory.analysis_memory_ids?.length || 0}</dd>
            </div>
            <div>
              <dt>응답 노출</dt>
              <dd>{memory.response_memory_ids?.length || 0}</dd>
            </div>
            <div>
              <dt>비공개 노출</dt>
              <dd>{memory.private_memory_exposed_count || 0}</dd>
            </div>
          </dl>
        </article>

        <article className="decisionPanel">
          <div className="panelTopline">
            <UserRoundCheck size={19} />
            <span>행동</span>
          </div>
          <h3>{context.alertLevel}</h3>
          <p>{urgent?.reason || "현재 긴급 보호자 알림은 생성되지 않았습니다."}</p>
          <div className="handoffList">
            {advisorRows.slice(0, 4).map((item) => (
              <div className="handoffRow" key={`${item.subject_id}-${item.next_action}`}>
                <strong>{item.subject_id}</strong>
                <span>{item.advisor || "담당자 비공개"}</span>
                <em>{item.scope}</em>
                <p>{item.next_action}</p>
              </div>
            ))}
            {!advisorRows.length ? <div className="emptyLine">상담 handoff 없음</div> : null}
          </div>
        </article>
      </section>

      <section className="agentGrid">
        {ANSWER_CARDS.map(([key, title, agentName, Icon]) => {
          const isExecuted = activeAgents.has(agentName);
          const isSkipped = skippedAgents.has(agentName);
          return (
            <article className={`agentCard ${isExecuted ? "executed" : ""} ${isSkipped ? "skipped" : ""}`} key={key}>
              <div className="agentCardHead">
                <Icon size={18} />
                <span>{agentName}</span>
              </div>
              <h3>{title}</h3>
              <p>{answer[key] || "이번 실행에서 아직 생성되지 않았습니다."}</p>
              <strong>{isExecuted ? "executed" : isSkipped ? "skipped" : "gate/fixed"}</strong>
            </article>
          );
        })}
      </section>

      <section className="auditGrid">
        <article className="tracePanel">
          <div className="sectionHeading compact">
            <span>검증/개선</span>
            <h2>Agent trace timeline</h2>
          </div>
          <div className="traceList">
            {trace.map((item) => (
              <div className="traceRow" key={item.id}>
                <span>{item.id}</span>
                <strong>{item.agent}</strong>
                <em>{item.phase}</em>
                <p>
                  {item.action}
                  {item.handoff_to ? ` → ${item.handoff_to}` : ""}
                </p>
              </div>
            ))}
            {!trace.length ? <div className="emptyLine">trace 생성 대기</div> : null}
          </div>
        </article>

        <article className="runtimePanel">
          <div className="sectionHeading compact">
            <span>Runtime Store(JSON)</span>
            <h2>데이터·메모리 상태</h2>
          </div>
          <div className="storeGrid">
            <div>
              <span>Persona seeds</span>
              <strong>{runtime?.persona?.seed_count || result?.persona_seed_summary?.seed_count || 0}</strong>
              <p>{asText(runtime?.persona?.source || result?.persona_seed_summary?.source, "source 대기")}</p>
            </div>
            <div>
              <span>Reflections</span>
              <strong>{runtime?.reflections?.reflections?.length || 0}</strong>
              <p>상담 재사용 메모리</p>
            </div>
            <div>
              <span>Playbooks</span>
              <strong>{runtime?.playbooks?.playbooks?.length || 0}</strong>
              <p>비식별 위험 패턴</p>
            </div>
            <div>
              <span>Skills</span>
              <strong>{runtime?.skills?.skills?.length || 0}</strong>
              <p>검증 절차 목록</p>
            </div>
          </div>
          <div className="executionList">
            <div>
              <span>실행 agent</span>
              <p>{asText(execution.executed_agents, "없음")}</p>
            </div>
            <div>
              <span>제외 agent</span>
              <p>{asText(execution.skipped_agents, "없음")}</p>
            </div>
            <div>
              <span>우선순위</span>
              <p>{asText(brain.priority_agents, "대기")}</p>
            </div>
          </div>
        </article>
      </section>

      {showJson ? (
        <section className="jsonPanel">
          <div className="sectionHeading compact">
            <span>시연영상 기록용</span>
            <h2>Agent 실행 JSON</h2>
          </div>
          <pre>{JSON.stringify(result || { status: "waiting_for_agent_run" }, null, 2)}</pre>
        </section>
      ) : null}
    </main>
  );
}

export default App;
