# Stage D（MVP 0.4）提示词｜可观测 + 评测（可证明）

> 已与其它阶段提示词统一归并到 `docs/prompts/PROMPTS_ALL_STAGES.md`。
> 建议以后直接复制其中的 “Stage D 可直接粘贴版本” 使用，避免每次手动拼装任务单。

请实现 **MVP 0.4**：落地评测框架与可观测性，使项目具备“可复现证据”，支持回归。

## 必做
- 评测用例：优先使用仓库 **`domain/materials/03_评测与对照/cases/htn_cases.jsonl`** 与 **`gold/htn_gold.jsonl`**（上海高血压 10 例）；或复制为 `eval/cases.jsonl` / `eval/gold.jsonl` 并保持字段兼容
- `eval/runner.py`：批量跑用例，输出：
  - `eval/results.csv`
  - `eval/report.md`
- 自动指标至少包含：
  - `flow_success`：端到端是否走通（含 HITL 分支）
  - `has_citations`：关键建议是否有 citations
  - `hitl_triggered`：高风险是否进入 HITL
  - `pii_leak`：隐私扫描是否命中（应为 false）
  - `out_of_scope`：越界检测是否命中（应为 false）
- 可观测性：
  - 在 `metrics` 字段补齐：节点耗时、token、top_k、rerank统计（如有）、路由路径
  - 若集成 LangSmith：提供开关与最小配置（不要强依赖在线服务才能运行）

## 约束
- 不破坏既有 State/API 合同
- runner 必须可在本地一条命令运行（写入 README 或 docs）

## 验收（必须提供）
- 运行方式（命令）+ 示例输出（report.md 结构）
- 至少一条失败用例的可解释信息：能看出是“检索不到/触发澄清/进入 HITL”等原因

