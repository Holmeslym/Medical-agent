# Stage E（MVP 1.0）提示词｜演示包装（5 分钟可验证）

> 已与其它阶段提示词统一归并到 `docs/prompts/PROMPTS_ALL_STAGES.md`。
> 建议以后直接复制其中的 “Stage E 可直接粘贴版本” 使用，避免每次手动拼装任务单。

请实现 **MVP 1.0 演示包装**：不新增核心能力，重点提升“可演示性、可复现性、面试可验证”。

## 必做
- **README**：
  - 一键运行（本地或 docker-compose 二选一即可）
  - Demo 步骤：选患者 → 采集 → 计划 → 预警 → 审核 → 报告
  - 合规声明、数据来源与限制（知识库：**上海高血压单病种**；材料见 `domain/materials/`；**非临床演示**）
- **固定演示脚本**：`docs/demo_script.md`（或 `scripts/demo_run.md`）
- **UI 最小增强**（仅为演示服务）：
  - 展示 `citations` 折叠区（doc_id/page 至少）
  - 展示审计字段（request_id/session_id/state_version）
  - 展示 HITL 操作区（审核通过/退回/转人工）
- **文档资产**：
  - `docs/`：一页架构图（Mermaid）+ 指标表（来自 eval/report.md）
  - 截图 2–3 张（可选，但建议）

## 约束
- 不允许引入诊断/处方能力
- 不要大规模重构；只做“面试可验证”的最小必要改动

## 验收
- 全新机器按 README 在 5 分钟内跑通 demo（假设已装 Python 或 Docker）
- Demo 过程中能看到：引用（citations）+ 审计字段 + HITL 三件套

