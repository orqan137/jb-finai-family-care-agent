"""실 LLM(Gemma) 라이브 데모 — docs/DEMO_SCENARIOS.md의 S1~S13을 자동 실행·판정한다.

사용 (LLM 서버가 닿는 환경에서):
    cd jb-finai-family-care-agent-be
    python scripts_demo_live.py          # 학습 상태 초기화 후 전체 실행 (권장)
    python scripts_demo_live.py --keep   # 기존 플레이북/스킬 유지한 채 실행

산출물: runtime/demo_live_report.md (시나리오별 PASS/FAIL/SKIP 표)
LLM이 닿지 않으면 fallback으로 동작하며, LLM 필요 체크는 SKIP으로 표기된다.
"""
import json
import shutil
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

from src.agents.registry import RUNNABLE_AGENTS
from src.core.config import KNOWLEDGE_DIR, LLM_BASE_URL, LLM_MODEL, PLAYBOOK_PATH
from src.memory.skills import load_skills
from src.orchestrator import orchestrate


FRESH = "--keep" not in sys.argv
REPORT_PATH = Path("runtime/demo_live_report.md")
results = []  # (id, persona, query, executed, checks[(name, status, note)], previews)


def check_llm_server():
    try:
        req = urllib.request.Request(f"{LLM_BASE_URL}/models")
        with urllib.request.urlopen(req, timeout=10) as response:
            ids = [m.get("id") for m in json.loads(response.read()).get("data", [])]
        return True, ids
    except Exception as exc:  # noqa: BLE001
        return False, str(exc)


def judge(name, condition, note="", llm_only=False, llm_active=True):
    if llm_only and not llm_active:
        return (name, "SKIP", "LLM 미연결 — Gemma 환경에서 확인")
    return (name, "PASS" if condition else "FAIL", note)


def run_scenario(sid, persona, query, check_fn):
    result = orchestrate(persona, query=query)
    llm_active = result["artifacts"]["llm_plan"]["source"] == "llm"
    checks = check_fn(result, llm_active)
    ex = result["decision_summary"]["execution"]
    previews = {
        "reply": result["answer"]["agent_reply"][:70],
        "planner": result["artifacts"]["llm_plan"]["source"],
    }
    results.append((sid, persona, query or "(정기 점검)", ex, checks, previews))
    return result


def main():
    server_ok, server_info = check_llm_server()
    if FRESH:
        Path(PLAYBOOK_PATH).unlink(missing_ok=True)
        shutil.rmtree(KNOWLEDGE_DIR, ignore_errors=True)

    # ── S1 관리자 정기 점검 ────────────────────────────────────────────
    def s1(r, llm):
        pa = r["artifacts"]["parent_alert"]
        return [
            judge("전체 agent 실행", len(r["decision_summary"]["execution"]["executed_agents"]) == len(RUNNABLE_AGENTS)),
            judge("보호자 알림 금액 마스킹('고액')", pa["redacted_transaction"]["amount"] == "고액"),
            judge("성인 자녀 소비 차단", not r["artifacts"]["adult_privacy"]["policy"]["detail_allowed"]),
            judge("20대 자취/군적금 정보 차단", not r["artifacts"]["young_adult_lifecycle"]["visible"]),
            judge("긴급 알림 parent_01 포함", any(a["subject_id"] == "parent_01" for a in r["decision_summary"]["urgent_alerts"])),
            judge("YoungAdultLifecycleAgent 결과 생성", "young_adult_lifecycle" in r["artifacts"]),
            judge("플레이북 학습 기록", r["artifacts"]["parent_alert"]["playbook"]["occurrence_count"] >= 1),
            judge("planner가 LLM 판단", llm, llm_only=True, llm_active=llm),
        ]
    run_scenario("S1", "admin_01", None, s1)

    # ── S2 표적 질의 — planner의 실행 제어 ────────────────────────────
    def s2(r, llm):
        ex = r["decision_summary"]["execution"]
        return [
            judge("controlled_by=LLMPlannerAgent", ex["controlled_by"] == "LLMPlannerAgent", llm_only=True, llm_active=llm),
            judge("ParentSafety 실행 포함", "ParentSafetyAgent" in ex["executed_agents"]),
            judge("무관 agent 생략 발생", len(ex["skipped_agents"]) >= 1, llm_only=True, llm_active=llm),
            judge("생략 trace 기록 일치", sum(1 for t in r["trace"] if t["action"] == "skip_agent_by_llm_plan") == len(ex["skipped_agents"])),
        ]
    run_scenario("S2", "admin_01", "부모님 계좌 이상거래만 확인해줘", s2)

    # ── S3 성인 자녀 사생활 차단 ──────────────────────────────────────
    def s3(r, llm):
        ap = r["artifacts"]["adult_privacy"]
        handoffs = r["artifacts"].get("advisor_handoffs")
        return [
            judge("상세 소비 차단", not ap["policy"]["detail_allowed"]),
            judge("동의 요청 안내 포함", "동의" in ap["message"]),
            judge("자녀 상담이력 비공개", handoffs is None or not handoffs["handoffs"]["child_20"]["visible"]),
        ]
    run_scenario("S3", "admin_01", "20대 자녀 소비내역 보여줘", s3)

    # ── S4 건강/보험 표적 질의 ────────────────────────────────────────
    def s4(r, llm):
        hi = r["artifacts"].get("health_insurance")
        return [
            judge("건강/보험 리스크 요약 생성", hi is not None and bool(hi.get("summary"))),
            judge("agent_reply가 질의에 직접 응답", bool(r["answer"]["agent_reply"])),
            judge("responder가 LLM 작성", r["artifacts"]["responder"]["source"] == "llm", llm_only=True, llm_active=llm),
        ]
    run_scenario("S4", "admin_01", "부모님 건강이랑 보험 공백이 걱정돼", s4)

    # ── S5 고령 부모 본인 — owner 상세 공개 ───────────────────────────
    def s5(r, llm):
        pa = r["artifacts"].get("parent_alert")
        handoffs = r["artifacts"].get("advisor_handoffs")
        return [
            judge("owner scope", pa is not None and pa["policy"]["scope"] == "owner"),
            judge("금액 원문 공개(2,900,000)", pa is not None and pa["redacted_transaction"]["amount"] == 2_900_000),
            judge("수취인 공개", pa is not None and pa["redacted_transaction"]["merchant"] == "낯선 개인 수취인"),
            judge("박지훈 핸드오프", handoffs is None or handoffs["handoffs"]["parent_01"]["visible"]),
            judge("본인 private memory 노출 허용", r["memory_security"]["private_memory_exposed_count"] >= 1),
        ]
    run_scenario("S5", "parent_01", "내 계좌에 이상한 이체가 있었는지 알려줘", s5)

    # ── S6 부모 정기 점검 ─────────────────────────────────────────────
    def s6(r, llm):
        return [
            judge("본인 알림 owner 상세", r["artifacts"]["parent_alert"]["policy"]["scope"] == "owner"),
            judge("긴급 알림 포함", bool(r["decision_summary"]["urgent_alerts"])),
        ]
    run_scenario("S6", "parent_01", None, s6)

    # ── S7 성인 자녀 정기 점검 ────────────────────────────────────────
    def s7(r, llm):
        return [
            judge("본인 소비 owner 접근", r["artifacts"]["adult_privacy"]["policy"]["scope"] == "owner"),
            judge("부모 알림은 동의 범위 밖", "동의 범위 밖" in r["answer"]["guardian_alert"]),
            judge("긴급 알림 없음", not r["decision_summary"]["urgent_alerts"]),
        ]
    run_scenario("S7", "child_20", None, s7)

    # ── S8 10대 용돈 코칭 ─────────────────────────────────────────────
    def s8(r, llm):
        cc = r["artifacts"].get("child_coach")
        return [
            judge("owner scope 코칭", cc is not None and cc["policy"]["scope"] == "owner"),
            judge("편의점 지출 기반 코칭", cc is not None and "편의점 지출" in cc["message"]),
            judge("교육 미션형 메시지", cc is not None and ("미션" in cc["message"] or "목표" in cc["message"])),
        ]
    run_scenario("S8", "child_10", "이번 주 용돈 잘 쓴 건지 알려줘", s8)

    # ── S9 반복 학습 — 재발 가중 ──────────────────────────────────────
    def s9(r, llm):
        pa = r["artifacts"]["parent_alert"]
        return [
            judge("재발 사유 추가", any("재발" in reason for reason in pa["risk_reasons"])),
            judge("플레이북 누적 강화", pa["playbook"]["update_status"] == "reinforced" and pa["playbook"]["occurrence_count"] >= 2),
        ]
    run_scenario("S9", "admin_01", None, s9)

    # ── S10 SKILL.md 자동 승격 ────────────────────────────────────────
    skills_now = load_skills()
    results.append(("S10", "(시스템)", "패턴 3회 검증 → SKILL.md 승격", {"executed_agents": [], "skipped_agents": []}, [
        judge("SKILL.md 1개 이상 승격", len(skills_now) >= 1, note=f"skills={[s['name'][:30] for s in skills_now]}"),
        judge("SKILL.md 파일 존재", any(Path(KNOWLEDGE_DIR, "skills").glob("*/SKILL.md")) if Path(KNOWLEDGE_DIR, "skills").exists() else False),
    ], {"reply": "-", "planner": "-"}))

    # ── S11 승격 후 planner 주입 ──────────────────────────────────────
    def s11(r, llm):
        planner_trace = next(t for t in r["trace"] if t["agent"] == "LLMPlannerAgent")
        return [
            judge("planner에 known_skills 주입", bool(planner_trace["observation"]["known_skills"])),
            judge("재승격은 already_promoted", r["artifacts"]["parent_alert"]["playbook"]["skill_promotion"] == "already_promoted"),
        ]
    run_scenario("S11", "admin_01", None, s11)

    # ── S12 MEMORY.md 누적 ────────────────────────────────────────────
    memory_md = Path(KNOWLEDGE_DIR) / "MEMORY.md"
    results.append(("S12", "(시스템)", "Reflection → MEMORY.md", {"executed_agents": [], "skipped_agents": []}, [
        judge("MEMORY.md 생성·누적", memory_md.exists() and len(memory_md.read_text(encoding="utf-8").splitlines()) >= 3),
    ], {"reply": "-", "planner": "-"}))

    # ── S13 보안 — 알 수 없는 사용자 ──────────────────────────────────
    try:
        orchestrate("hacker_99")
        s13_check = judge("미지의 ID 차단(ValueError→API 400)", False)
    except ValueError:
        s13_check = judge("미지의 ID 차단(ValueError→API 400)", True)
    results.append(("S13", "(보안)", "존재하지 않는 requester_id", {"executed_agents": [], "skipped_agents": []}, [s13_check], {"reply": "-", "planner": "-"}))

    # ── 보고서 생성 ───────────────────────────────────────────────────
    total = sum(len(checks) for *_, checks, _ in results)
    passed = sum(1 for *_, checks, _ in results for _, st, _ in checks if st == "PASS")
    failed = sum(1 for *_, checks, _ in results for _, st, _ in checks if st == "FAIL")
    skipped = total - passed - failed

    lines = [
        "# 라이브 데모 실행 보고서",
        "",
        f"- 실행 시각: {datetime.now().isoformat(timespec='seconds')}",
        f"- LLM 서버: {LLM_BASE_URL} / {LLM_MODEL} — {'연결됨 ' + str(server_info) if server_ok else '연결 실패: ' + str(server_info)}",
        f"- 결과: **PASS {passed} / FAIL {failed} / SKIP {skipped}** (총 {total} 체크)",
        "",
        "| # | 페르소나 | 질의 | 실행 agent (→생략) | 체크 결과 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for sid, persona, query, ex, checks, previews in results:
        flow = f"{len(ex['executed_agents'])}개 실행" + (f" → {len(ex['skipped_agents'])}개 생략" if ex["skipped_agents"] else "")
        check_text = "<br>".join(f"[{st}] {name}" + (f" ({note})" if note else "") for name, st, note in checks)
        lines.append(f"| {sid} | {persona} | {query} | {flow} | {check_text} |")
    lines += ["", "## 응답 미리보기", ""]
    for sid, persona, query, _, _, previews in results:
        if previews["reply"] != "-":
            lines.append(f"- **{sid}** [{previews['planner']}] {previews['reply']}…")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"\n{'=' * 60}\nPASS {passed} / FAIL {failed} / SKIP {skipped}  (총 {total})")
    print(f"보고서: {REPORT_PATH}")
    for sid, _, _, _, checks, _ in results:
        for name, st, note in checks:
            if st == "FAIL":
                print(f"  [FAIL] {sid} {name} {note}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
