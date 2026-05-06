from __future__ import annotations

from eval.runner import (
    _check_gold,
    _explain_outcome,
    _flow_success,
    _has_real_citations,
    _initial_state_for_case,
    _vitals_from_case,
)


def test_vitals_from_latest_reading() -> None:
    case = {
        "followup_intake": {
            "home_bp_readings": [{"sbp": 120, "dbp": 80}, {"sbp": 130, "dbp": 85}],
        }
    }
    v = _vitals_from_case(case)
    assert v["blood_pressure"]["sbp"] == 130
    assert v["blood_pressure"]["dbp"] == 85


def test_has_real_citations_placeholder_only() -> None:
    assert _has_real_citations([{"doc_id": "cdf-agent/rag-no-hit", "page": 0}]) is False
    assert _has_real_citations([{"doc_id": "kb_x", "page": 1}]) is True


def test_flow_success_terminal_actions() -> None:
    assert _flow_success("COMPLETED") is True
    assert _flow_success("NEED_MORE_INFO") is True
    assert _flow_success("HUMAN_REVIEW") is True
    assert _flow_success("IDLE") is False


def test_check_gold_subset_citations() -> None:
    state = {
        "risk_flags": {"level": "low"},
        "human_review_required": False,
        "citations": [{"doc_id": "a"}, {"doc_id": "b"}],
    }
    gold = {
        "expected": {
            "risk_level": "low",
            "human_review_required": False,
            "expected_citations": [{"doc_id": "a"}],
        }
    }
    gr, gh, gc = _check_gold(state, gold)
    assert gr and gh and gc


def test_explain_need_more_info() -> None:
    s = _explain_outcome(
        next_action="NEED_MORE_INFO",
        has_citations=False,
        hitl_triggered=False,
        planner_err=False,
        rag_no_hit=False,
        gold_citations_ok=True,
        gold_risk_ok=True,
        gold_hitl_ok=True,
    )
    assert "澄清" in s


def test_initial_state_carries_patient_profile() -> None:
    case = {
        "case_id": "x",
        "patient_profile": {"patient_id": "p1", "age": 50},
        "followup_intake": {"home_bp_readings": [], "medication_taken": False},
        "user_query": "hello",
    }
    st = _initial_state_for_case(case, session_id="s1")
    assert st["patient_profile"]["patient_id"] == "p1"
    assert st["medications"]  # medication_taken false → 非空占位
