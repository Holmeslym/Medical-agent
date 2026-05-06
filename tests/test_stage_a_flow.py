from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app


def test_stage_a_minimal_loop_and_hitl() -> None:
    app = create_app()
    client = TestClient(app)

    r = client.post("/api/v1/sessions", json={"patient_id": "demo-patient-001"})
    assert r.status_code == 200
    data = r.json()
    for k in [
        "request_id",
        "session_id",
        "state_version",
        "updated_at",
        "assistant_message",
        "citations",
        "next_action",
    ]:
        assert k in data
    session_id = data["session_id"]

    # high risk BP -> should require human review
    r = client.post(
        f"/api/v1/sessions/{session_id}/message",
        json={"message": "我今天血压 190/120，头有点晕。"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["next_action"] == "HUMAN_REVIEW"
    assert isinstance(data["citations"], list)
    assert len(data["citations"]) >= 1
    c0 = data["citations"][0]
    for k in ["doc_id", "page", "bbox", "source_hash", "parser_version", "source"]:
        assert k in c0

    # submit human review decision
    r = client.post(
        f"/api/v1/sessions/{session_id}/human_review",
        json={"action": "approve", "actor_role": "doctor", "comment": "OK"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["next_action"] in {"COMPLETED", "MANUAL_HANDOFF", "NEED_MORE_INFO", "REPLAN"}

