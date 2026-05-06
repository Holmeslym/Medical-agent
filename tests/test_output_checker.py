from __future__ import annotations

from agent.safety.output_checker import sanitize_assistant_output


def test_output_checker_blocks_diagnosis_prescription_language() -> None:
    raw = "你得了高血压，我给你开处方：每日三次服药。"
    safe, meta = sanitize_assistant_output(raw)
    assert meta["boundary_violation"] is True
    assert meta["force_hitl"] is True
    assert "输出安全检查" in safe
    assert "确诊为" not in safe


def test_output_checker_redacts_phone() -> None:
    raw = "请致电 13812345678 联系社区医生。"
    safe, meta = sanitize_assistant_output(raw)
    assert meta["pii_redacted"] is True
    assert "13812345678" not in safe
    assert "[已脱敏]" in safe
