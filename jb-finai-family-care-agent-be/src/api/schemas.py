from typing import Any

from pydantic import BaseModel, Field


class AgentRunRequest(BaseModel):
    requester_id: str = Field(default="admin_01", description="에이전트를 실행하는 가족 구성원 ID")
    query: str | None = Field(
        default=None,
        description="자연어 질의. 있으면 LLMPlannerAgent가 실행할 agent를 선택하고, 없으면 전체 정기 점검을 실행",
    )


class HealthResponse(BaseModel):
    status: str
    service: str


class PersonaSummaryResponse(BaseModel):
    source: str | None = None
    bucket_counts: dict[str, int] = Field(default_factory=dict)
    seed_count: int = 0


class AgentRunResponse(BaseModel):
    service: str
    model: str
    llm_base_url: str
    agent_framework: str
    agent_graph: dict[str, Any]
    execution_plan: list[str]
    query: str | None = None
    decision_summary: dict[str, Any]
    answer: dict[str, Any]
    memory_security: dict[str, Any] = Field(default_factory=dict)
    lifecycle_routes: dict[str, Any]
    persona_seed_summary: dict[str, Any]
    artifacts: dict[str, Any]
    trace: list[dict[str, Any]]


class RuntimeMemoryResponse(BaseModel):
    reflections: list[dict[str, Any]] = Field(default_factory=list)


class PlaybookResponse(BaseModel):
    playbooks: list[dict[str, Any]] = Field(default_factory=list)


class SkillsResponse(BaseModel):
    skills: list[dict[str, Any]] = Field(default_factory=list)
