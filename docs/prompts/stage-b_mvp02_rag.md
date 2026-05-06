# Stage B（MVP 0.2）提示词｜RAG 工程化（强证据落地）

> 已与其它阶段提示词统一归并到 `docs/prompts/PROMPTS_ALL_STAGES.md`。
> 建议以后直接复制其中的 “Stage B 可直接粘贴版本” 使用，避免每次手动拼装任务单。

请实现 **MVP 0.2**：把 Planner 从 mock citations 升级为真实 Modular RAG，并保证可测试、可观测、可回指证据。

## 约束（必须遵守）
- 不得破坏 Stage A 的 **State/API 合同**（只能扩展，不可改坏字段语义与返回结构）。
- RAG 必须模块化，至少拆成四段并各自独立函数/类：
  - `rewrite` / `retrieve(hybrid)` / `rerank` / `compress`
- **Hybrid（与蓝图 §4.0.D 一致）**：**本地 `BAAI/bge-m3`（`FlagEmbedding`）** 对 query 与 chunk **同时编码稠密 + 稀疏向量**；**Qdrant** 使用 **命名 dense + sparse**，维度与 `rag/qdrant_schema.py` 常量对齐；**不外挂 BM25**。
- `metrics` 必须记录：`top_k`、（如有）`rerank_scores`、`context_tokens`、耗时等。
- `citations` 必须至少包含：`doc_id`、`page`（`bbox/source_hash/parser_version` 有则更好）。
- 先支持 **数字版文本主路径**（md/txt/html 或 PDF）；OCR/按需 VLM 图述可在后续阶段按蓝图 §4.2 扩展。

## 实现范围
- 新增 `rag/ingest/`：将知识库文件入库（优先 `domain/materials/01_知识库/` 下 **中文 md + 官方 PDF（若已下载）**；chunk 策略遵循蓝图 §4.2.3a；向量写入 Qdrant **dense+sparse**）
- 新增 `rag/pipeline/`：实现 rewrite/retrieve/rerank/compress，并提供最小可运行入口
- 修改 `Planner` 节点：调用 RAG，生成 `followup_plan`（结构化）+ `citations`

## 验收标准（必须提供）
- 最小知识库样例：
  - 若仓库不放 PDF：请写清 `data/` 放置路径与运行命令
- 单测：
  - 给定 query 能返回 `citations`，且 `citations` 字段结构完整
- 端到端示例：
  - 通过 API 调用 `message` 后响应中可看到 `citations`

## 禁止项
- 不要把 OCR/图表语义化塞进本阶段
- 不要改 UI（除非为了展示 citations 的最小必要改动）

