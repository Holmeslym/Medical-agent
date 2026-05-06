# 工程文档索引（docs）

本目录存放 **CDF-Agent** 的开发方法论、接口合同与可复用协作提示词；与代码目录（见《慢性病随访Agent项目蓝图》§4.0.A）及领域素材目录 **`domain/`** 并列。

| 路径 | 说明 |
|------|------|
| [开发流程.md](./开发流程.md) | 阶段里程碑（A–E）、质量闸门、Cursor 任务单格式 |
| [合同_状态与接口.md](./合同_状态与接口.md) | State / API / citations 宪法；**先改合同再改代码** |
| [prompts/](./prompts/) | 阶段定基线提示词 + `iteration_template.md` 日常迭代 |

**领域与 RAG 素材**（知识库样例、评测 JSONL）不在 `docs/`，而在 **`domain/materials/`**（见 `domain/README.md`）。

---

## Stage B（MVP 0.2）RAG 入库与检索（工程验收）

### 依赖（示例）

本仓库未强制锁定顶层 `requirements.txt`；运行 `rag/` 至少需要：

- `qdrant-client`、`FlagEmbedding`、`torch`（与蓝图 §4.0.D 一致：本地 `BAAI/bge-m3` 稠密+稀疏，Hybrid 入 Qdrant）

### Qdrant

- 默认连接：`QDRANT_URL`（未设置时为 `http://127.0.0.1:6333`）。
- 本地可参考：`docker run -p 6333:6333 qdrant/qdrant:latest`。

### 知识库路径（最小样例）

- 入库 Markdown 根目录（演示素材）：**`domain/materials/01_知识库/`**（递归读取 `.md`）。

### 入库命令（仓库根目录）

```bash
python -m rag.ingest --kb-root domain/materials/01_知识库 --recreate-collection
```

### 检索观测字段（Planner → State）

- `metrics.planner_rag`：`top_k`、`rerank_scores`、`context_tokens_est`（估算）、各阶段耗时、`dense_hits`/`sparse_hits` 等。
- **查看方式**：`GET /api/v1/sessions/{session_id}` 响应中的 `state.metrics.planner_rag`。

### 自动化测试

```bash
python -m pytest tests/ -q
```

说明：`pytest` 会通过 **`QDRANT_URL=:memory:`** 与 **`rag/ingest/demo_kb.py`** 注入最小向量库，加载本地 **bge-m3** 编码（首次可能较慢；缓存后可较快）。

---

## Stage C（MVP 0.3）风险与合规硬化（验收）

### 能力摘要

- **澄清门控**：`Intake` 缺少血压等关键结构化字段时，`next_action=NEED_MORE_INFO`，图在 `Planner` 前结束（与 `docs/合同_状态与接口.md` §4.1 一致）。
- **高风险 HITL**：规则命中危急血压阈值时，`next_action=HUMAN_REVIEW`，`human_review_required=true`，进入 `HumanReview` 节点；文案含非诊断性就医提示。
- **输出安全检查器**：`agent/safety/output_checker.py` 对 `Reporter` 汇总文本做 **越界扫描**（诊断/处方/替代医嘱类表述）与 **隐私扫描**（手机/身份证/可定位地址线索）；越界则降级拦截并可 `force_hitl`，隐私则脱敏为 `[已脱敏]`。
- **审计字段**：`request_id` / `session_id` / `model_name` / `prompt_version` 写入 state，并在 `POST /message`、`POST /human_review` 的 JSON 响应中返回（扩展字段 `human_review_required` 同步返回）。

### HITL 动作（`POST /api/v1/sessions/{id}/human_review`）

- `approve` / `reject`（回 `Intake` 澄清链）/ `reject_replan`（回 `Planner`）/ `escalate`（`MANUAL_HANDOFF`，`review_decision` 落 state）。

### 自动化验收用例

```bash
python -m pytest tests/test_stage_c_safety_hitl.py tests/test_output_checker.py -q
```

---

## Stage D（MVP 0.4）可观测 + 评测（回归证据）

### 一次性跑完全部高血压演示用例（10 例）

在仓库根目录执行（读取 `domain/materials/03_评测与对照/` 下 `htn_cases.jsonl` + `htn_gold.jsonl`，写入 `eval/results.csv` 与 `eval/report.md`）：

```bash
python eval/runner.py
```

可选参数：

```bash
python eval/runner.py --cases path/to/cases.jsonl --gold path/to/gold.jsonl --out-dir eval
```

### State.metrics（可观测字段摘要）

- **`route_path`** / **`node_timings_ms`**：每个请求在 `run_user_message` / `apply_human_review` 前会重置，仅反映本轮 LangGraph 经过的节点与耗时（见 `agent/graph.py` 包装）。
- **`planner_rag`**：`top_k`、`dense_hits` / `sparse_hits`、`rerank_method`、`rerank_scores`、`context_tokens_est`、`rag_total_ms` 等（RAG 模块产出）。
- **`tokens`**：`context_tokens_est`、`compress_chunks_used`、`rerank_method` 等汇总（当前为 **mock-LLM**，无真实 API token；上下文用量来自 compress 估算）。

### LangSmith / LangChain Tracing（可选，非强依赖）

- 默认 **不启用** 任何在线 trace 也可完整跑通 runner 与 API。
- 若需 LangSmith，可自行设置官方文档推荐的环境变量（例如 `LANGCHAIN_TRACING_V2`、`LANGCHAIN_API_KEY`）；**未设置时代码路径不依赖在线服务**。

### 自动化测试（评测辅助函数）

```bash
python -m pytest tests/test_eval_runner.py -q
```
