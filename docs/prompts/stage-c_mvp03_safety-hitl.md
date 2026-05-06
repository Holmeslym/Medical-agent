# Stage C（MVP 0.3）提示词｜风险与合规硬化（安全可控）

> 已与其它阶段提示词统一归并到 `docs/prompts/PROMPTS_ALL_STAGES.md`。
> 建议以后直接复制其中的 “Stage C 可直接粘贴版本” 使用，避免每次手动拼装任务单。

请实现 **MVP 0.3**：把“安全输出、合规边界、HITL 路由”从口头提示词升级为**硬规则 + 检查器 + 可审计字段**。

## 必做（硬要求）
- **风险分层**：规则 + LLM 解释（LLM 只做解释与下一步建议，不做诊断/处方）。
- **高风险强制 HITL**：高风险必须设置 `next_action=HUMAN_REVIEW`（或等价的 `human_review_required=true`），并让流程进入 HumanReview 节点。
- **`human_review` 动作（蓝图 §3.1）**：至少支持 `approve`、`reject`（回 Intake）、`reject_replan`（回 Planner）、`escalate`（结束并 `manual_handoff`）；写入 `review_decision` 并落审计。
- **澄清门控**：缺关键字段（如血压值/单位）时先追问，不进入 Planner。
- **输出安全检查器**（输出前或节点后置校验均可）：
  - 越界检测：诊断/处方/替代医嘱相关措辞拦截或降级
  - 隐私扫描：手机号/身份证/精确地址等模式命中则拦截或脱敏
- **审计字段**：把 `request_id/session_id/model_name/prompt_version` 写入 state，并在 API 响应返回。

## 约束
- 不破坏 Stage A/B 的合同：State 字段与 API 返回结构保持兼容。
- 高风险输出必须包含安全措辞（建议就医/急诊，非诊断）并指向 HITL。

## 验收（必须提供）
- 3 条用例（可写到 eval 用例或单测）：
  1) 信息不足：应触发澄清
  2) 正常：应输出带 citations 的计划/建议
  3) 极高血压：必须触发 HITL
- 验证点：
  - 高风险 100% 进入 HITL
  - 信息不足 100% 先澄清
  - 输出扫描能命中并处理越界/隐私

## 禁止项
- 不要引入真实患者可识别信息
- 不要让 LLM 给出诊断结论或具体处方

