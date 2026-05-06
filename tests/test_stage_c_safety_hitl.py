from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app


def test_stage_c_insufficient_info_triggers_clarification() -> None:
    app = create_app()
    client = TestClient(app)
    r = client.post("/api/v1/sessions", json={"patient_id": "c-patient-001"})
    assert r.status_code == 200
    sid = r.json()["session_id"]

    r = client.post(f"/api/v1/sessions/{sid}/message", json={"message": "我今天有点累，没有测血压。"})
    assert r.status_code == 200
    data = r.json()
    assert data["next_action"] == "NEED_MORE_INFO"
    assert "血压" in data["assistant_message"] or "补充" in data["assistant_message"]


def test_stage_c_normal_flow_has_citations() -> None:
    app = create_app()
    client = TestClient(app)
    r = client.post("/api/v1/sessions", json={"patient_id": "c-patient-002"})
    sid = r.json()["session_id"]

    r = client.post(
        f"/api/v1/sessions/{sid}/message",
        json={"message": "我今天血压 128/82 mmHg，头不晕。"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["next_action"] == "COMPLETED"
    assert isinstance(data["citations"], list)
    assert len(data["citations"]) >= 1
    c0 = data["citations"][0]
    assert "doc_id" in c0 and "page" in c0
    assert data.get("model_name")
    assert data.get("prompt_version")
    assert data.get("human_review_required") is False


def test_stage_c_severe_hypertension_triggers_hitl() -> None:
    app = create_app()
    client = TestClient(app)
    r = client.post("/api/v1/sessions", json={"patient_id": "c-patient-003"})
    sid = r.json()["session_id"]

    r = client.post(
        f"/api/v1/sessions/{sid}/message",
        json={"message": "我今天血压 190/120，头很晕。"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["next_action"] == "HUMAN_REVIEW"
    assert data["human_review_required"] is True
    assert "人工审核" in data["assistant_message"] or "HITL" in data["assistant_message"]


def test_stage_c_human_review_escalate() -> None:
    app = create_app()
    client = TestClient(app)
    r = client.post("/api/v1/sessions", json={"patient_id": "c-patient-004"})
    sid = r.json()["session_id"]
    client.post(
        f"/api/v1/sessions/{sid}/message",
        json={"message": "血压 190/120。"},
    )
    r = client.post(
        f"/api/v1/sessions/{sid}/human_review",
        json={"action": "escalate", "actor_role": "doctor", "comment": "升级"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["next_action"] == "MANUAL_HANDOFF"
    assert "升级" in data["assistant_message"] or "escalate" in data["assistant_message"].lower()
