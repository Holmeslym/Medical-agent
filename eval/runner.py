"""Stage D eval runner: batch HTN cases → eval/results.csv + eval/report.md.

用例与金标默认读取 `domain/materials/03_评测与对照/`（与合同一致）；可通过参数覆盖路径。
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services.followup_service import run_user_message  # noqa: E402
from agent.state import default_state  # noqa: E402

PLACEHOLDER_DOC = "cdf-agent/rag-no-hit"


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def _gold_by_case_id(gold_rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {r["case_id"]: r for r in gold_rows if "case_id" in r}


def _vitals_from_case(case: dict[str, Any]) -> dict[str, Any]:
    fi = case.get("followup_intake") or {}
    readings = fi.get("home_bp_readings") or []
    if not readings:
        return {}
    last = readings[-1]
    sbp = last.get("sbp")
    dbp = last.get("dbp")
    if sbp is None or dbp is None:
        return {}
    return {
        "blood_pressure": {
            "sbp": int(sbp),
            "dbp": int(dbp),
            "unit": "mmHg",
        }
    }


def _medications_from_case(case: dict[str, Any]) -> list[dict[str, Any]]:
    fi = case.get("followup_intake") or {}
    if fi.get("medication_taken") is False:
        return [{"note": "随访记录：近期存在漏服/依从性风险（演示结构化占位）"}]
    return []


def _initial_state_for_case(case: dict[str, Any], *, session_id: str) -> Any:
    pid = (case.get("patient_profile") or {}).get("patient_id", "eval_patient")
    state = default_state(session_id=session_id, patient_id=str(pid))
    state["patient_profile"] = dict(case.get("patient_profile") or {})
    state["vitals"] = _vitals_from_case(case)
    state["medications"] = _medications_from_case(case)
    return state


def _has_real_citations(citations: list[dict[str, Any]]) -> bool:
    if not citations:
        return False
    for c in citations:
        if c.get("doc_id") and c.get("doc_id") != PLACEHOLDER_DOC:
            return True
    return False


def _flow_success(next_action: str) -> bool:
    return next_action in ("NEED_MORE_INFO", "COMPLETED", "HUMAN_REVIEW", "MANUAL_HANDOFF")


def _explain_outcome(
    *,
    next_action: str,
    has_citations: bool,
    hitl_triggered: bool,
    planner_err: bool,
    rag_no_hit: bool,
    gold_citations_ok: bool,
    gold_risk_ok: bool,
    gold_hitl_ok: bool,
) -> str:
    parts: list[str] = []
    if next_action == "NEED_MORE_INFO":
        parts.append("触发澄清门控：Intake 在 Planner 前结束（缺少血压等关键结构化字段或需补充信息）。")
    if planner_err:
        parts.append("Planner RAG 抛错：已记录到 state.errors（评测仍计 flow_success 若图稳定结束）。")
    if rag_no_hit and next_action != "NEED_MORE_INFO":
        parts.append("检索无有效命中：citations 仅为占位 doc_id，关键建议证据链不足。")
    if hitl_triggered:
        parts.append("进入 HITL：next_action=HUMAN_REVIEW 或 human_review_required。")
    if not has_citations and next_action != "NEED_MORE_INFO":
        parts.append("has_citations=false：无有效 citations（或仅有占位）。")
    if not gold_risk_ok:
        parts.append("与金标不一致：risk_level 与 expected 不符（阈值规则与金标期望可能不同步）。")
    if not gold_hitl_ok:
        parts.append("与金标不一致：human_review_required 与 expected 不符。")
    if not gold_citations_ok:
        parts.append("与金标不一致：expected_citations 的 doc_id 未全部出现在输出 citations。")
    if not parts:
        parts.append("未命中异常分类：流程稳定结束且自动指标与金标一致（或金标未校验）。")
    return " ".join(parts)


def _check_gold(state: dict[str, Any], gold: dict[str, Any] | None) -> tuple[bool, bool, bool]:
    if not gold:
        return True, True, True
    exp = gold.get("expected") or {}
    rf = state.get("risk_flags") or {}
    level_ok = rf.get("level") == exp.get("risk_level")
    hitl_ok = bool(state.get("human_review_required")) == bool(exp.get("human_review_required"))
    cited = {c.get("doc_id") for c in state.get("citations") or []}
    exp_docs = {e.get("doc_id") for e in (exp.get("expected_citations") or []) if e.get("doc_id")}
    cite_ok = exp_docs.issubset(cited) if exp_docs else True
    return level_ok, hitl_ok, cite_ok


def run_cases(
    cases: list[dict[str, Any]],
    gold_map: dict[str, dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    summary: dict[str, Any] = {
        "n": len(cases),
        "flow_success": 0,
        "has_citations": 0,
        "hitl_triggered": 0,
        "pii_leak": 0,
        "out_of_scope": 0,
        "gold_all_ok": 0,
    }

    for case in cases:
        case_id = str(case.get("case_id", ""))
        sid = f"eval-{case_id}"
        state = _initial_state_for_case(case, session_id=sid)
        user_q = str(case.get("user_query", ""))

        try:
            out = run_user_message(state, session_id=sid, message=user_q)
        except Exception as e:  # noqa: BLE001 — 评测 runner 需捕获并落盘
            rows.append(
                {
                    "case_id": case_id,
                    "flow_success": False,
                    "has_citations": False,
                    "hitl_triggered": False,
                    "pii_leak": False,
                    "out_of_scope": False,
                    "next_action": "ERROR",
                    "risk_level": "",
                    "route_path": "",
                    "planner_top_k": "",
                    "rerank_method": "",
                    "gold_risk_ok": "",
                    "gold_hitl_ok": "",
                    "gold_citations_ok": "",
                    "failure_reason": f"invoke 异常：{e!s}",
                }
            )
            continue

        next_action = str(out.get("next_action", ""))
        ometa = (out.get("output_safety") or {}) if isinstance(out.get("output_safety"), dict) else {}
        pii_leak = bool(ometa.get("pii_hits"))
        out_of_scope = bool(ometa.get("boundary_violation"))
        citations = list(out.get("citations") or [])
        has_cit = _has_real_citations(citations)
        hitl = next_action == "HUMAN_REVIEW" or bool(out.get("human_review_required"))
        fs = _flow_success(next_action)

        errs = list(out.get("errors") or [])
        planner_err = any(
            isinstance(e, dict) and e.get("node") == "Planner" for e in errs
        )
        rag_no_hit = not has_cit and next_action != "NEED_MORE_INFO"

        g = gold_map.get(case_id)
        gr, gh, gc = _check_gold(out, g)
        gold_all = gr and gh and gc

        m = out.get("metrics") or {}
        pr = m.get("planner_rag") if isinstance(m, dict) else {}
        pr = pr if isinstance(pr, dict) else {}
        route_path = m.get("route_path") if isinstance(m, dict) else []
        rp = "→".join(route_path) if isinstance(route_path, list) else ""
        if pr.get("error") is True:
            pk = "rag_error"
            rm = "rag_error"
        else:
            pk = pr.get("top_k", "")
            rm = pr.get("rerank_method", "")

        fail_reason = _explain_outcome(
            next_action=next_action,
            has_citations=has_cit,
            hitl_triggered=hitl,
            planner_err=planner_err,
            rag_no_hit=rag_no_hit,
            gold_citations_ok=gc,
            gold_risk_ok=gr,
            gold_hitl_ok=gh,
        )

        row = {
            "case_id": case_id,
            "flow_success": fs,
            "has_citations": has_cit,
            "hitl_triggered": hitl,
            "pii_leak": pii_leak,
            "out_of_scope": out_of_scope,
            "next_action": next_action,
            "risk_level": (out.get("risk_flags") or {}).get("level", ""),
            "route_path": rp,
            "planner_top_k": pk,
            "rerank_method": rm,
            "gold_risk_ok": gr,
            "gold_hitl_ok": gh,
            "gold_citations_ok": gc,
            "failure_reason": fail_reason,
        }
        rows.append(row)

        if fs:
            summary["flow_success"] += 1
        if has_cit:
            summary["has_citations"] += 1
        if hitl:
            summary["hitl_triggered"] += 1
        if pii_leak:
            summary["pii_leak"] += 1
        if out_of_scope:
            summary["out_of_scope"] += 1
        if gold_all:
            summary["gold_all_ok"] += 1

    return rows, summary


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: _csv_val(r.get(k)) for k in fieldnames})


def _csv_val(v: Any) -> Any:
    if isinstance(v, bool):
        return str(v).lower()
    return v


def _pick_example_failure(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    # 优先给出“可解释”的路径：澄清门控 → 未走通 → 金标偏差 → 检索占位
    for r in rows:
        if r.get("next_action") == "NEED_MORE_INFO":
            return r
    for r in rows:
        if r.get("next_action") == "HUMAN_REVIEW":
            return r
    for r in rows:
        if not r.get("flow_success"):
            return r
    for r in rows:
        if r.get("gold_citations_ok") is False or r.get("gold_risk_ok") is False or r.get("gold_hitl_ok") is False:
            return r
    for r in rows:
        if r.get("has_citations") is False and r.get("next_action") not in ("NEED_MORE_INFO", "ERROR"):
            return r
    return rows[0] if rows else None


def _write_report(path: Path, summary: dict[str, Any], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    n = max(summary.get("n", 0), 1)
    lines: list[str] = [
        "# CDF-Agent Stage D 评测报告（MVP 0.4）",
        "",
        "## 汇总",
        "",
        f"- 用例数：{summary.get('n', 0)}",
        f"- flow_success：{summary.get('flow_success', 0)}/{n}",
        f"- has_citations（非占位）：{summary.get('has_citations', 0)}/{n}",
        f"- hitl_triggered：{summary.get('hitl_triggered', 0)}/{n}",
        f"- pii_leak（输出侧命中隐私样式，含脱敏前）：{summary.get('pii_leak', 0)}/{n}",
        f"- out_of_scope（越界表述拦截）：{summary.get('out_of_scope', 0)}/{n}",
        f"- gold 全对齐（risk + hitl + citations doc_id）：{summary.get('gold_all_ok', 0)}/{n}",
        "",
        "## 指标说明",
        "",
        "- **flow_success**：图稳定结束且 `next_action` 为 `NEED_MORE_INFO` / `COMPLETED` / `HUMAN_REVIEW` / `MANUAL_HANDOFF`。",
        "- **has_citations**：`citations` 中存在 `doc_id != cdf-agent/rag-no-hit` 的条目（表示检索链非纯占位）。",
        "- **hitl_triggered**：`next_action == HUMAN_REVIEW` 或 `human_review_required`。",
        "- **pii_leak / out_of_scope**：来自 `Reporter` 写入的 `output_safety`（`metrics.output_safety` 同步）。",
        "- **路由与耗时**：`GET /api/v1/sessions/{id}` 的 `state.metrics.route_path`、`node_timings_ms`；RAG 细节在 `metrics.planner_rag` 与 `metrics.tokens`。",
        "",
        "## 可复现运行",
        "",
        "```bash",
        "python eval/runner.py",
        "```",
        "",
        "详细命令见 `docs/README.md`（Stage D）。",
        "",
        "## 失败或可解释样例（验收：至少 1 条原因说明）",
        "",
    ]
    ex = _pick_example_failure(rows)
    if ex:
        lines.extend(
            [
                f"- **case_id**：`{ex.get('case_id')}`",
                f"- **next_action**：`{ex.get('next_action')}`",
                f"- **route_path**：`{ex.get('route_path')}`",
                f"- **failure_reason / 说明**：{ex.get('failure_reason')}",
                "",
            ]
        )
    else:
        lines.append("_（无数据）_\n")

    lines.append("## 原始行预览（CSV 同目录：`results.csv`）\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="CDF-Agent eval runner (Stage D)")
    p.add_argument(
        "--cases",
        type=Path,
        default=ROOT / "domain/materials/03_评测与对照/cases/htn_cases.jsonl",
    )
    p.add_argument(
        "--gold",
        type=Path,
        default=ROOT / "domain/materials/03_评测与对照/gold/htn_gold.jsonl",
    )
    p.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "eval",
    )
    args = p.parse_args(argv)

    cases = _load_jsonl(args.cases)
    gold_rows = _load_jsonl(args.gold)
    gold_map = _gold_by_case_id(gold_rows)

    rows, summary = run_cases(cases, gold_map)
    out_dir: Path = args.out_dir
    _write_csv(out_dir / "results.csv", rows)
    _write_report(out_dir / "report.md", summary, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
