from __future__ import annotations

import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException

from app.schemas.session import (
    CreateSessionRequest,
    HumanReviewRequest,
    MessageRequest,
    SessionResponse,
    SessionStateResponse,
)
from app.services.followup_service import apply_human_review, run_user_message
from app.services.session_store import store


router = APIRouter(tags=["sessions"])


def _to_session_response(session_id: str, state: dict, updated_at: datetime) -> SessionResponse:
    return SessionResponse(
        request_id=state.get("request_id", ""),
        session_id=session_id,
        state_version=state.get("state_version", ""),
        updated_at=updated_at,
        assistant_message=state.get("assistant_message", ""),
        citations=state.get("citations", []) or [],
        next_action=state.get("next_action", "IDLE"),
        model_name=state.get("model_name", "") or "",
        prompt_version=state.get("prompt_version", "") or "",
        human_review_required=bool(state.get("human_review_required", False)),
    )


@router.post("/sessions", response_model=SessionResponse)
def create_session(req: CreateSessionRequest) -> SessionResponse:
    session_id = str(uuid.uuid4())
    rec = store.create(session_id=session_id, patient_id=req.patient_id)
    # initial response returns required envelope
    rec.state["request_id"] = str(uuid.uuid4())
    rec.state["updated_at"] = rec.updated_at.isoformat()
    store.save(session_id=session_id, state=rec.state)
    return _to_session_response(session_id, rec.state, rec.updated_at)


@router.post("/sessions/{session_id}/message", response_model=SessionResponse)
def post_message(session_id: str, req: MessageRequest) -> SessionResponse:
    rec = store.get(session_id)
    if not rec:
        raise HTTPException(status_code=404, detail="session_not_found")
    updated = run_user_message(rec.state, session_id=session_id, message=req.message)
    rec = store.save(session_id=session_id, state=updated)
    return _to_session_response(session_id, rec.state, rec.updated_at)


@router.get("/sessions/{session_id}", response_model=SessionStateResponse)
def get_session(session_id: str) -> SessionStateResponse:
    rec = store.get(session_id)
    if not rec:
        raise HTTPException(status_code=404, detail="session_not_found")
    state = rec.state
    return SessionStateResponse(
        request_id=state.get("request_id", ""),
        session_id=session_id,
        state_version=state.get("state_version", ""),
        updated_at=rec.updated_at,
        next_action=state.get("next_action", "IDLE"),
        assistant_message=state.get("assistant_message", ""),
        citations=state.get("citations", []) or [],
        state=state,
        model_name=state.get("model_name", "") or "",
        prompt_version=state.get("prompt_version", "") or "",
        human_review_required=bool(state.get("human_review_required", False)),
    )


@router.post("/sessions/{session_id}/human_review", response_model=SessionResponse)
def human_review(session_id: str, req: HumanReviewRequest) -> SessionResponse:
    rec = store.get(session_id)
    if not rec:
        raise HTTPException(status_code=404, detail="session_not_found")

    updated = apply_human_review(
        rec.state,
        session_id=session_id,
        action=req.action,
        actor_role=req.actor_role,
        comment=req.comment,
    )
    rec = store.save(session_id=session_id, state=updated)
    return _to_session_response(session_id, rec.state, rec.updated_at)

