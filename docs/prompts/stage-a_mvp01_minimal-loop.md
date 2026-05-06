# Stage A（MVP 0.1）提示词｜最小闭环（先跑通）

> 已与其它阶段提示词统一归并到 `docs/prompts/PROMPTS_ALL_STAGES.md`。
> 建议以后直接复制其中的 “Stage A 可直接粘贴版本” 使用，避免每次手动拼装任务单。

## Stage A 可直接粘贴版本（6 块任务单）

```text
本次目标：
只实现 Stage A（MVP 0.1）最小闭环：LangGraph 主链路跑通 + FastAPI message 驱动 +（如已有）Streamlit 最小展示；RAG/citations 允许 mock，但必须端到端贯通。

允许改动范围：
仅限 app/ agent/ ui/ tests/ docs/README.md（禁止跨目录顺手重构；禁止引入 OCR/入库/复杂 UI）。

合同约束（不可破坏，只能扩展）：
- LangGraph StateGraph 是唯一编排层；图必须包含独立节点：Intake → Planner → Executor → Risk → Reporter → HumanReview（与《慢性病随访Agent项目蓝图》一致；Executor 可为“依从性/今日任务摘要”占位，但节点不得省略）。
- Typed State 必须集中定义在 agent/state.py；字段至少包含：
  messages, patient_id, patient_profile, vitals, medications,
  followup_plan, adherence, risk_flags, citations, metrics, errors, next_action, state_version
- API 至少具备等价能力（路径按仓库约定，但能力必须齐备）：
  POST /api/v1/sessions
  POST /api/v1/sessions/{session_id}/message
  GET  /api/v1/sessions/{session_id}
  POST /api/v1/sessions/{session_id}/human_review
- 每次响应必须返回：request_id, session_id, state_version, updated_at, assistant_message, citations, next_action
- citations 结构必须真实（哪怕 mock）：doc_id/page/bbox/source_hash/parser_version

合规与安全（不得违反）：
- 不诊断不处方，不替代医生医嘱
- 高风险必须 HITL：next_action=HUMAN_REVIEW（或等价字段），并进入 HumanReview 节点
- 输出不得包含隐私字段（姓名/手机号/身份证/精确地址等）

验收标准（必须可验证）：
- 提供最小调用示例：创建 session → 发 message → 返回 next_action/citations → 触发 human_review
- 关键字段贯通：citations 从 Planner 产生 → Reporter 汇总 → API 响应返回（UI 若存在需展示）
- 至少 1 个自动化验证：pytest 单测（schema 或路由）或等价脚本

交付物：
- 代码：State + LangGraph 图 + FastAPI 端点 +（如有）Streamlit 最小界面
- 最小测试/用例 + 简短运行说明（README 或 docs/demo_script.md）
```

