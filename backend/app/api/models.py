from pydantic import BaseModel, Field
from typing import Any
from enum import Enum


class AgentStatus(str, Enum):
    PLANNING = "planning"
    RESEARCHING = "researching"
    ANALYZING = "analyzing"
    SYNTHESIZING = "synthesizing"
    COMPLETE = "complete"
    ERROR = "error"


class ResearchRequest(BaseModel):
    query: str = Field(..., min_length=10, max_length=2000)
    session_id: str | None = None
    use_rag: bool = True
    collections: list[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    session_id: str


class IngestRequest(BaseModel):
    collection: str = Field(..., pattern=r"^[a-zA-Z0-9_-]+$")
    documents: list[dict[str, str]]


class ToolCall(BaseModel):
    tool_name: str
    input: dict[str, Any]
    output: Any | None = None
    duration_ms: int | None = None


class AgentEvent(BaseModel):
    event_type: str
    agent: str
    status: AgentStatus
    content: str | None = None
    tool_call: ToolCall | None = None
    sources: list[dict[str, str]] = Field(default_factory=list)


class ResearchResponse(BaseModel):
    session_id: str
    query: str
    report: str
    sources: list[dict[str, str]]
    tool_calls_count: int
    agent_steps: list[AgentEvent]
