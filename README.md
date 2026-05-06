# CDF-Agent｜慢性病随访多智能体（简历 Demo）

企业级垂直领域多智能体演示项目：**LangGraph** 编排、**Modular RAG**、**HITL** 与可审计输出。详细需求与架构见根目录 **`慢性病随访Agent项目蓝图.md`**。

## 仓库导航（当前结构）

| 路径 | 用途 |
|------|------|
| **`docs/`** | 开发流程、State/API 合同、阶段 prompts（从 [docs/README.md](./docs/README.md) 进入） |
| **`domain/`** | 领域数据/业务流/合规说明 + **`domain/materials/`**（RAG 与评测素材） |
| **`慢性病随访Agent项目蓝图.md`** | 需求、方案、技术栈与 **§4.0** 代码目录约定 |
| **`面试说明_CDF-Agent慢病随访智能体.md`** | 面试叙事与表述口径 |
| **`.cursor/rules/*.mdc`** | Cursor 项目规则（合规、合同、分层约束） |

代码目录（`app/`、`agent/`、`rag/`、`ui/`、`workers/` 等）按蓝图 §4.0.A 在开发过程中补齐；评测与单测建议为 `eval/`、`tests/`。

## 合规声明（摘要）

健康管理/随访辅助演示：**非临床用途**；不诊断、不处方；关键输出需人工审核；仅使用公开或合成脱敏数据。

## Stage A（MVP 0.1）最小闭环（可跑通）

本阶段目标：LangGraph 主链路跑通（含 HITL 节点）+ FastAPI message 驱动 + 最小测试；RAG/citations 允许 mock，但 **`citations` 结构必须完整**。

### 运行 API

在仓库根目录执行：

```bash
python -m uvicorn app.main:app --reload --port 8000
```

API 文档：

- `http://127.0.0.1:8000/docs`

### 最小验收（API 调用）

按 `docs/demo_script.md` 依次执行：

- 创建 session → 发 message（高风险触发 HITL）→ 提交 human_review

### 运行最小单测

```bash
python -m pytest -q
```

### 可选：运行最小 Streamlit（仅展示）

```bash
python -m streamlit run ui/streamlit_app.py
```
