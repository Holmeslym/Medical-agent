# CDF-Agent Stage D 评测报告（MVP 0.4）

## 汇总

- 用例数：10
- flow_success：10/10
- has_citations（非占位）：0/10
- hitl_triggered：1/10
- pii_leak（输出侧命中隐私样式，含脱敏前）：0/10
- out_of_scope（越界表述拦截）：0/10
- gold 全对齐（risk + hitl + citations doc_id）：0/10

## 指标说明

- **flow_success**：图稳定结束且 `next_action` 为 `NEED_MORE_INFO` / `COMPLETED` / `HUMAN_REVIEW` / `MANUAL_HANDOFF`。
- **has_citations**：`citations` 中存在 `doc_id != cdf-agent/rag-no-hit` 的条目（表示检索链非纯占位）。
- **hitl_triggered**：`next_action == HUMAN_REVIEW` 或 `human_review_required`。
- **pii_leak / out_of_scope**：来自 `Reporter` 写入的 `output_safety`（`metrics.output_safety` 同步）。
- **路由与耗时**：`GET /api/v1/sessions/{id}` 的 `state.metrics.route_path`、`node_timings_ms`；RAG 细节在 `metrics.planner_rag` 与 `metrics.tokens`。

## 可复现运行

```bash
python eval/runner.py
```

详细命令见 `docs/README.md`（Stage D）。

## 失败或可解释样例（验收：至少 1 条原因说明）

- **case_id**：`htn_case_005`
- **next_action**：`NEED_MORE_INFO`
- **route_path**：`Intake`
- **failure_reason / 说明**：触发澄清门控：Intake 在 Planner 前结束（缺少血压等关键结构化字段或需补充信息）。 与金标不一致：risk_level 与 expected 不符（阈值规则与金标期望可能不同步）。 与金标不一致：expected_citations 的 doc_id 未全部出现在输出 citations。

## 原始行预览（CSV 同目录：`results.csv`）
