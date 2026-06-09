from fastapi import APIRouter

from src.agents.family_wm import orchestrate
from src.api.schemas import (
    AgentRunRequest,
    AgentRunResponse,
    HealthResponse,
    PersonaSummaryResponse,
    RuntimeMemoryResponse,
)
from src.core.data_store import load_persona_seeds, load_runtime_memory


router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["system"])
def health():
    return {"status": "ok", "service": "family-lifelong-wm-agent"}


@router.post("/agent/run", response_model=AgentRunResponse, tags=["agent"])
def run_agent(request: AgentRunRequest | None = None):
    requester_id = request.requester_id if request else "admin_01"
    return orchestrate(requester_id=requester_id)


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
