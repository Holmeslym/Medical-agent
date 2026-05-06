# Stage B smoke checklist（RAG MVP 0.2）

手工或脚本均可复用的最小验收清单：

1. **入库**：`python -m rag.ingest --kb-root domain/materials/01_知识库 --recreate-collection`
2. **API**：创建 session → `POST /message` → 响应 `citations[]` 含 `doc_id/page` → `GET /session` 可见 `metrics.planner_rag`
3. **降级**：清空集合或构造无关 query → `citations` 仍为结构化占位（`doc_id=cdf-agent/rag-no-hit`），文案提示需人工确认
