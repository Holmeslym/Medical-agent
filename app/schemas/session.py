from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class CitationModel(BaseModel):
    doc_id: str
    page: int
    bbox: list[float] = Field(default_factory=list)
    source_hash: str
    parser_version: str
    source: str


class CreateSessionRequest(BaseModel):
    patient_id: str = Field(..., description="脱敏/模拟患者 ID（禁止真实 PII）")


class MessageRequest(BaseModel):
    message: str


class HumanReviewRequest(BaseModel):
    action: Literal["approve", "reject", "reject_replan", "escalate"]
    comment: Optional[str] = None
    actor_role: Literal["doctor", "admin"] = "doctor"


class SessionResponse(BaseModel):
    request_id: str
    session_id: str
    state_version: str
    updated_at: datetime
    assistant_message: str
    citations: list[CitationModel]
    next_action: str
    model_name: str = ""
    prompt_version: str = ""
    human_review_required: bool = False


class SessionStateResponse(BaseModel):
    request_id: str
    session_id: str
    state_version: str
    updated_at: datetime
    next_action: str
    assistant_message: str
    citations: list[CitationModel]
    state: dict[str, Any]
    model_name: str = ""
    prompt_version: str = ""
    human_review_required: bool = False

