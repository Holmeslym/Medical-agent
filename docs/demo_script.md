# Stage A（MVP 0.1）最小闭环演示脚本

> 目标：**不依赖 UI**，仅通过 API 验收“建会话 → 发消息驱动图 → 返回 citations/next_action → 触发 human_review”闭环。

## 1) 启动 API

在仓库根目录执行：

```bash
python -m uvicorn app.main:app --reload --port 8000
```

## 2) 创建会话

```bash
curl -s -X POST "http://127.0.0.1:8000/api/v1/sessions" ^
  -H "Content-Type: application/json" ^
  -d "{\"patient_id\":\"demo-patient-001\"}"
```

记下返回的 `session_id`。

## 3) 发消息驱动图（高风险 → HITL）

```bash
curl -s -X POST "http://127.0.0.1:8000/api/v1/sessions/<SESSION_ID>/message" ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"我今天血压 190/120，头有点晕。\"}"
```

验收点：

- 响应必须包含：`request_id/session_id/state_version/updated_at/assistant_message/citations/next_action`
- `next_action` 应为 `HUMAN_REVIEW`
- `citations[0]` 至少包含：`doc_id/page/bbox/source_hash/parser_version/source`

## 4) 触发人工审核（human_review）

```bash
curl -s -X POST "http://127.0.0.1:8000/api/v1/sessions/<SESSION_ID>/human_review" ^
  -H "Content-Type: application/json" ^
  -d "{\"action\":\"approve\",\"actor_role\":\"doctor\",\"comment\":\"OK\"}"
```

验收点：

- `next_action` 变为 `COMPLETED`（或系统等价的流程结束态）

