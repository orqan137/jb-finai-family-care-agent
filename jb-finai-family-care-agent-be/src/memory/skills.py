"""스킬 기억(Skill Memory) — 검증된 대응 절차를 Hermes 방식의 마크다운으로 저장한다.

Hermes(skills/<name>/SKILL.md)·OpenClaw(MEMORY.md) 관례를 금융 케어에 맞게 변형:
- MEMORY.md : ReflectionAgent가 남기는 운영 원칙을 큐레이션 누적 (중복 제거, 최근 100개)
- SKILL.md  : 같은 이상거래 패턴을 임계치(3회) 이상 처리해 검증되면
              frontmatter + 절차 본문으로 승격. planner 사전지식으로 주입된다.

민감정보 규칙은 플레이북과 동일 — 비식별 특징과 절차만 저장하고
금액 원문·수취인·계좌는 절대 쓰지 않는다.
"""
import datetime
import re
from pathlib import Path

from src.core import config, llm_client


PROMOTION_THRESHOLD = 3   # 이 횟수 이상 관찰된 패턴만 스킬로 승격
MAX_MEMORY_LINES = 100    # MEMORY.md 무한 증식 방지


def _knowledge_dir(path=None):
    return Path(path) if path else Path(config.KNOWLEDGE_DIR)


def _skills_dir(path=None):
    return _knowledge_dir(path) / "skills"


def _memory_md(path=None):
    return _knowledge_dir(path) / "MEMORY.md"


def _slug(signature):
    return re.sub(r"[^a-z0-9]+", "-", signature.lower()).strip("-")


SKILL_FALLBACK_BODY = """## 절차
1. 본인 확인 및 이체 중단 여부 확인
2. 전담 은행원 상담 연결
3. 가족 보호자에게 비식별 요약 알림 (동의 범위 내)

## 주의
- 정확한 금액·수취인·계좌는 동의 범위 밖이면 공개하지 않는다.
- 되돌릴 수 없는 금융 행동 대신 확인과 상담 연결을 권장한다.
"""


def maybe_promote_playbook(playbook, path=None):
    """임계치 이상 검증된 플레이북을 SKILL.md로 승격한다. 미달이면 None."""
    if playbook.get("occurrence_count", 0) < PROMOTION_THRESHOLD:
        return None
    slug = _slug(playbook["signature"])
    skill_file = _skills_dir(path) / slug / "SKILL.md"
    if skill_file.exists():
        return {"name": slug, "status": "already_promoted", "path": str(skill_file)}

    body, source = llm_client.call_llm(
        "다음 비식별 이상거래 패턴 정보를 보고, 같은 패턴 재발 시 따라야 할 대응 절차를 "
        "한국어 마크다운(## 절차, ## 주의 섹션)으로 작성하라. 금액·수취인·계좌 원문은 쓰지 마라.",
        str({key: playbook.get(key) for key in ("signature", "risk_features", "recommended_actions", "occurrence_count")}),
        SKILL_FALLBACK_BODY,
        max_tokens=380,
    )
    frontmatter = (
        "---\n"
        f"name: {slug}\n"
        f'description: "반복 관찰된 이상거래 패턴({playbook["signature"]}) 대응 절차"\n'
        "version: 1.0.0\n"
        f"occurrence_count: {playbook['occurrence_count']}\n"
        f"promoted_at: {datetime.date.today().isoformat()}\n"
        "tags: [fraud-pattern, family-care, auto-promoted]\n"
        "privacy: 비식별 패턴 특징만 포함\n"
        "---\n\n"
    )
    skill_file.parent.mkdir(parents=True, exist_ok=True)
    skill_file.write_text(frontmatter + f"# {slug}\n\n{body}\n", encoding="utf-8")
    return {"name": slug, "status": "promoted", "source": source, "path": str(skill_file)}


def load_skills(path=None):
    """planner 주입·API 노출용 — SKILL.md frontmatter 요약 목록."""
    skills = []
    base = _skills_dir(path)
    if not base.exists():
        return skills
    for skill_file in sorted(base.glob("*/SKILL.md")):
        try:
            text = skill_file.read_text(encoding="utf-8")
        except OSError:
            continue
        meta = {"name": skill_file.parent.name, "description": ""}
        if text.startswith("---"):
            for line in text.split("---", 2)[1].splitlines():
                if ":" in line:
                    key, value = line.split(":", 1)
                    if key.strip() in {"name", "description", "occurrence_count", "promoted_at"}:
                        meta[key.strip()] = value.strip().strip('"')
        skills.append(meta)
    return skills


def append_memory_md(content, path=None):
    """운영 원칙을 MEMORY.md에 누적한다. 동일 내용은 중복 기록하지 않는다."""
    md = _memory_md(path)
    md.parent.mkdir(parents=True, exist_ok=True)
    lines = md.read_text(encoding="utf-8").splitlines() if md.exists() else ["# MEMORY — 가족금융 케어 운영 원칙", ""]
    if any(content in line for line in lines):
        return {"status": "duplicate_skipped"}
    bullets = [line for line in lines[2:] if line.strip()]
    bullets.append(f"- {datetime.date.today().isoformat()} {content}")
    md.write_text("\n".join(lines[:2] + bullets[-MAX_MEMORY_LINES:]) + "\n", encoding="utf-8")
    return {"status": "appended"}
