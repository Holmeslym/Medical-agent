from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal, NotRequired, TypedDict


STATE_VERSION = "v1"
PARSER_VERSION = "md-chunk-v1"
PROMPT_VERSION = "stage-c-v0"
MODEL_NAME = "mock-llm"


class Citation(TypedDict):
    doc_id: str
    page: int
    bbox: list[float]
    source_hash: str
    parser_version: str
    source: str


class ChatMessage(TypedDict):
    role: Literal["system", "user", "assistant", "doctor", "admin"]
    content: str
    created_at: str
    meta: NotRequired[dict[str, Any]]


class ReviewDecision(TypedDict, total=False):
    action: Literal["approve", "reject", "reject_replan", "escalate"]
    comment: str
    actor_role: Literal["doctor", "admin"]
    created_at: str


class CDFState(TypedDict, total=False):
    # --- contract required (docs/合同_状态与接口.md) ---
    state_version: str
    messages: list[ChatMessage]
    patient_id: str
    patient_profile: dict[str, Any]
    vitals: dict[str, Any]
    medications: list[dict[str, Any]]
    followup_plan: dict[str, Any]
    adherence: dict[str, Any]
    risk_flags: dict[str, Any]
    rag_context: list[dict[str, Any]]
    citations: list[Citation]
    metrics: dict[str, Any]
    errors: list[dict[str, Any]]
    next_action: str

    # audit fields (also required by contract)
    request_id: str
    session_id: str
    model_name: str
    prompt_version: str
    updated_at: str

    # extension fields allowed by contract (集中定义在此)
    assistant_message: str
    review_decision: ReviewDecision
    human_review_required: bool
    output_safety: dict[str, Any]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_message(
    *, role: ChatMessage["role"], content: str, meta: dict[str, Any] | None = None
) -> ChatMessage:
    msg: ChatMessage = {"role": role, "content": content, "created_at": now_iso()}
    if meta:
        msg["meta"] = meta
    return msg


def default_state(*, session_id: str, patient_id: str) -> CDFState:
    return CDFState(
        state_version=STATE_VERSION,
        messages=[],
        patient_id=patient_id,
        patient_profile={},
        vitals={},
        medications=[],
        followup_plan={},
        adherence={},
        risk_flags={},
        rag_context=[],
        citations=[],
        metrics={},
        errors=[],
        next_action="IDLE",
        request_id="",
        session_id=session_id,
        model_name=MODEL_NAME,
        prompt_version=PROMPT_VERSION,
        updated_at=now_iso(),
        assistant_message="",
        human_review_required=False,
        output_safety={},
    )

