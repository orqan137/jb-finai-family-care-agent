from fastapi import APIRouter, HTTPException

from src.orchestrator import orchestrate
from src.api.schemas import (
    AgentRunRequest,
    AgentRunResponse,
    HealthResponse,
    PersonaSummaryResponse,
    PlaybookResponse,
    RuntimeMemoryResponse,
    SkillsResponse,
)
from src.core.data_store import load_persona_seeds
from src.memory.playbook import load_playbooks
from src.memory.skills import load_skills
from src.memory.store import load_runtime_memory


router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["system"])
def health():
    return {"status": "ok", "service": "family-lifelong-wm-agent"}


@router.post("/agent/run", response_model=AgentRunResponse, tags=["agent"])
def run_agent(request: AgentRunRequest | None = None):
    requester_id = request.requester_id if request else "admin_01"
    query = request.query if request else None
    if query is not None and not query.strip():
        query = None
    try:
        return orchestrate(requester_id=requester_id, query=query)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/api/run", response_model=AgentRunResponse, include_in_schema=False)
def run_agent_legacy(request: AgentRunRequest | None = None):
    return run_agent(request)


@router.get("/persona/summary", response_model=PersonaSummaryResponse, tags=["data"])
def persona_summary():
    seeds = load_persona_seeds()
    return {
        "source": seeds.get("source"),
        "bucket_counts": seeds.get("bucket_counts", {}),
        "seed_count": len(seeds.get("seeds", [])),
    }


@router.get("/memory/reflections", response_model=RuntimeMemoryResponse, tags=["memory"])
def memory_reflections():
    return load_runtime_memory()


@router.get("/memory/playbooks", response_model=PlaybookResponse, tags=["memory"])
def memory_playbooks():
    """학습된 이상거래/공격 패턴 플레이북 (비식별 특징만 저장됨)."""
    return load_playbooks()


@router.get("/memory/skills", response_model=SkillsResponse, tags=["memory"])
def memory_skills():
    """Hermes식 SKILL.md로 승격된 검증 절차 목록 (비식별)."""
    return {"skills": load_skills()}
