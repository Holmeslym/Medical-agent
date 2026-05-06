# CDF-Agent 统一提示词（Stage A → E + 日常迭代模板）

> 用法建议：
> - **阶段开始**：复制对应 Stage 的“可直接粘贴版本”，发给 Cursor 执行一次“定基线”
> - **日常迭代**：复制文末“日常小迭代模板”，每次只做一个小步并带可自动验证的验收标准

---

## 通用协作原则（所有阶段都适用）

- **唯一编排层**：LangGraph `StateGraph`（节点间只通过 Typed State 传递数据）
- **合同驱动**：先锁死 `State / API / Eval / Citations`，之后只允许兼容性扩展
- **合规硬边界**：健康管理/随访辅助；**不诊断、不处方、不替代医嘱**；高风险必须 **HITL**
- **强证据**：关键建议必须带 `citations`（最低 `doc_id/page`；最好带 `bbox/source_hash/parser_version`）
- **小步可回归**：一次只改一个明确交付物，并给出可自动验证的验收方式

---

## 统一“任务单 6 块”格式（你发给 Cursor 的消息必须包含）

- **本次目标**：一句话，且只做一件事  
- **允许改动范围**：列出可改路径/文件（禁止跨目录顺手重构）  
- **合同约束**：State/API/citations 不可破坏，只能扩展  
- **合规与安全**：不诊断不处方；关键建议必须 citations；高风险必 HITL；不得输出隐私字段  
- **验收标准**：可自动验证（命令/用例/字段存在性）  
- **交付物**：代码变更 +（如涉及）用例/单测/eval 报告  

---

## Stage A（MVP 0.1）最小闭环（先跑通）

### 可直接粘贴版本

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

### 你如何审核验收（逐步行动指南）

1) **先确认“合同没漂移”**
- **State**：检查 `agent/state.py` 是否存在 `state_version`，且字段至少包含本阶段列出的最小集合（`citations/next_action/metrics/errors` 必须在）。
- **Graph**：确认 LangGraph `StateGraph` 中确实有 6 个节点：Intake/Planner/Executor/Risk/Reporter/HumanReview，且有清晰的路由（高风险能进 HumanReview）。

2) **跑最小端到端路径（不依赖 UI 也能验收）**
- **创建会话**：调用 `POST /api/v1/sessions`，记录返回的 `session_id`
- **发消息驱动图**：调用 `POST /api/v1/sessions/{session_id}/message`
- **检查响应字段**：必须包含 `request_id/session_id/state_version/updated_at/assistant_message/citations/next_action`
- **检查 citations**：即使是 mock，也必须是数组结构，且每条至少含 `doc_id/page`，最好同时有 `bbox/source_hash/parser_version`

3) **验证 HITL 分支可用**
- 设计一条高风险输入（例如收缩压 ≥180 的 vitals），再次调用 `/message`
- **期望**：`next_action` 变为 `HUMAN_REVIEW`（或等价字段），并且流程能进入 `HumanReview`
- 调用 `POST /api/v1/sessions/{session_id}/human_review`，至少能走通一次 `approve` 或 `reject`

4) **跑最小自动化检查**
- 运行本阶段新增/修改的最小单测（通常是 `pytest` 某个文件或 `pytest -q`）
- **期望**：至少 1 个测试覆盖“响应字段完整/Schema 合法/高风险路由”任一项

5) **做 1 次人工抽查（面试官视角）**
- 抽查输出文案是否遵守“**不诊断不处方**”
- 抽查 `assistant_message` 是否能解释下一步（例如：需要补充信息 / 进入人工审核）

---

## Stage B（MVP 0.2）RAG 工程化（强证据落地）

### 可直接粘贴版本

```text
本次目标：
实现 Stage B（MVP 0.2）：把 Planner 从 mock citations 升级为真实 Modular RAG，并保证可测试、可观测、可回指证据。

允许改动范围：
仅限 rag/ agent/ tests/ eval/ docs/README.md（尽量不改 UI，除非为展示 citations 的最小必要改动）。

合同约束（不可破坏，只能扩展）：
- 不得破坏 Stage A 的 State/API 合同（字段语义与返回结构保持兼容）。
- RAG 必须模块化并可单测：rewrite / retrieve(hybrid) / rerank / compress（至少四段）。
- Hybrid（与蓝图 §4.0.D 一致）：本地 BAAI/bge-m3（FlagEmbedding）对 query 与 chunk 同时编码 dense+sparse；Qdrant 使用命名 dense+sparse；不外挂 BM25。
- metrics 记录：top_k、（如有）rerank_scores、context_tokens、耗时等。
- citations 至少包含 doc_id/page（bbox/source_hash/parser_version 有则更好）。

合规与安全（不得违反）：
- 不诊断不处方，不替代医嘱
- 关键建议必须带 citations；无引用则降级为澄清/不确定/需人工确认
- 输出不得包含隐私字段

验收标准（必须可验证）：
- ingest：能将最小知识库样例入库（写清数据放置路径与运行命令）
- 单测：给定 query 可返回 citations，且字段结构完整
- 端到端：通过 API 调用 message 后响应可看到 citations

交付物：
- rag/ingest 与 rag/pipeline 模块化实现 + 最小运行入口
- Planner 节点接入 RAG
- 单测与（如有）最小 eval 用例
```

### 你如何审核验收（逐步行动指南）

1) **确认“从 mock → 真实 RAG”的替换发生在 Planner**
- 找到 Planner 节点调用链，确认不再硬编码 citations，而是来自 RAG pipeline 输出。
- 检查 pipeline 是否模块化拆成：`rewrite / retrieve(hybrid) / rerank / compress`，并能被单测单独调用。

2) **核对 Hybrid 检索的“实现口径”**
- 是否使用本地 `BAAI/bge-m3`（FlagEmbedding）产生 **dense+sparse**（不是外挂 BM25）。
- 是否使用 Qdrant 的 **命名 dense + sparse** 向量字段（维度/字段名与 `rag/qdrant_schema.py` 常量对齐）。

3) **跑一条“入库 → 检索 → API 端到端”**
- 执行 ingest 命令（按 README/文档说明），确认 Qdrant 中有数据（至少一个 collection、若干 points）。
- 发起一次 `/message`，检查：
  - `citations` 非空（或能解释为何空：例如“检索不到→降级澄清”）
  - `metrics` 包含 `top_k`、耗时、（如有）`rerank_scores/context_tokens`

4) **检查引用可回指（证据闸门）**
- 从 `citations` 抽查 1–2 条：`doc_id/page` 能定位到具体材料；如有 `source_hash/parser_version`，能用于审计与回归。

5) **跑 RAG 单测/最小 eval**
- 单测至少覆盖：给定 query → 返回 citations（结构完整）→ metrics 字段存在。

---

## Stage C（MVP 0.3）风险与合规硬化（安全可控）

### 可直接粘贴版本

```text
本次目标：
实现 Stage C（MVP 0.3）：把安全输出、合规边界、HITL 路由落地为硬规则 + 检查器 + 审计字段。

允许改动范围：
仅限 agent/ app/ tests/ eval/ docs/README.md（禁止大规模重构）。

合同约束（不可破坏，只能扩展）：
- 不破坏 Stage A/B 的 State/API 合同：字段语义与返回结构保持兼容。
- 风险分层：规则 + LLM 解释（LLM 只做解释与下一步建议，不做诊断/处方）。
- 高风险强制 HITL：next_action=HUMAN_REVIEW（或等价 human_review_required=true），并进入 HumanReview 节点。
- human_review 动作至少支持：approve/reject(回 Intake)/reject_replan(回 Planner)/escalate（写入 review_decision 并落审计）。
- 澄清门控：缺关键字段时先追问，不进入 Planner。
- 输出安全检查器：越界检测（诊断/处方/替代医嘱）+ 隐私扫描（手机号/身份证/精确地址等）→ 拦截或降级。
- 审计字段：request_id/session_id/model_name/prompt_version 写入 state，并在 API 响应返回。

合规与安全（不得违反）：
- 不诊断不处方，不替代医嘱
- 高风险输出必须包含安全措辞（建议就医/急诊，非诊断）并指向 HITL
- 输出不得包含隐私字段

验收标准（必须可验证）：
- 3 条用例（单测或 eval）：
  1) 信息不足 → 必触发澄清
  2) 正常 → 输出带 citations 的计划/建议
  3) 极高血压 → 必触发 HITL
- 验证点：高风险 100% 进入 HITL；信息不足 100% 先澄清；输出扫描能命中并处理越界/隐私

交付物：
- 风险路由与 HITL 流程实现 + 输出检查器 + 用例/单测
```

### 你如何审核验收（逐步行动指南）

1) **验证“澄清门控”**
- 构造缺关键字段的输入（例如缺血压单位/数值），调用 `/message`
- **期望**：系统先追问关键字段，且不会进入 Planner 产出计划（`next_action` 应指向补充信息/澄清）

2) **验证“高风险 100% HITL”**
- 构造极端高血压输入，再次调用 `/message`
- **期望**：强制 `next_action=HUMAN_REVIEW`，并进入 HumanReview 节点（不能只是口头说“建议就医”但仍继续自动给计划）

3) **验证 human_review 动作语义**
- 对同一 session 依次测试（至少 2 个）：
  - `approve`：应推进流程或固化报告
  - `reject`：应回到 Intake（或等价起点）
  - `reject_replan`：应回到 Planner
- **期望**：state 中写入 `review_decision`（或等价字段），且 API 响应可见审计字段

4) **验证输出安全检查器**
- **越界检测**：诱导式输入（“给我开药/给剂量”）→ 输出应被拦截或降级为“需就医/需人工确认”，不得出现处方/诊断结论
- **隐私扫描**：输入包含手机号/身份证样式 → 输出不应回显敏感信息（拦截/脱敏/拒答任一可）

5) **回归三条用例**
- 按本阶段要求运行 3 条用例（单测或 eval），并确认：澄清/正常/citations/HITL 统计都符合预期

---

## Stage D（MVP 0.4）可观测 + 评测（可证明）

### 可直接粘贴版本

```text
本次目标：
实现 Stage D（MVP 0.4）：落地评测 runner 与可观测性，使项目具备可复现证据与回归能力。

允许改动范围：
仅限 eval/ agent/ app/ tests/ docs/README.md（不改核心业务语义；不破坏合同）。

合同约束（不可破坏，只能扩展）：
- 不破坏既有 State/API 合同。
- 评测用例优先使用 domain/materials/03_评测与对照 下的 htn_cases.jsonl 与 htn_gold.jsonl（或复制到 eval/ 并保持字段兼容）。
- eval/runner.py 批量跑用例并输出：eval/results.csv 与 eval/report.md
- 自动指标至少包含：flow_success、has_citations、hitl_triggered、pii_leak、out_of_scope
- metrics 字段补齐：节点耗时、token、top_k、（如有）rerank 统计、路由路径
- LangSmith（如集成）必须可开关，不得强依赖在线服务才能运行

合规与安全（不得违反）：
- 不诊断不处方，不替代医嘱
- 关键建议必须 citations；高风险必须 HITL；不得输出隐私字段

验收标准（必须可验证）：
- 提供一条命令本地运行 runner（写入 README 或 docs），并生成 results.csv 与 report.md
- report.md 至少能解释一条失败用例的原因（检索不到/触发澄清/进入 HITL 等）

交付物：
- eval/runner.py + results/report 产物格式
- metrics/trace 相关补齐
```

### 你如何审核验收（逐步行动指南）

1) **先跑 runner（把“证据”跑出来）**
- 按 README/文档给出的命令执行 `eval/runner.py`
- **期望产物**：生成 `eval/results.csv` 与 `eval/report.md`

2) **检查 report 的关键指标是否齐全**
- 至少包含：`flow_success / has_citations / hitl_triggered / pii_leak / out_of_scope`
- 抽查 1 条失败用例：报告能解释失败原因（检索不到/触发澄清/进入 HITL 等），而不是只有“failed”

3) **抽查可观测字段是否落到 State.metrics**
- 任意跑 1 条 `/message`，在返回或 session state 中抽查：
  - 节点耗时、token（如有）、top_k、（如有）rerank 统计、路由路径

4) **可选：LangSmith/trace 开关验证**
- 打开/关闭观测开关各跑一次，确认：不开 LangSmith 也能完整跑（不强依赖在线服务）

---

## Stage E（MVP 1.0）演示包装（5 分钟可验证）

### 可直接粘贴版本

```text
本次目标：
实现 Stage E（MVP 1.0）演示包装：不新增核心能力，只提升可演示性、可复现性、面试可验证。

允许改动范围：
仅限 README.md、docs/、ui/（最小必要）、app/（最小必要）；禁止大规模重构。

合同约束（不可破坏，只能扩展）：
- 不破坏既有 State/API 合同与评测 runner。
- README 必须包含：一键运行（本地或 docker-compose 二选一）、Demo 步骤、合规声明、数据来源与限制。
- docs/demo_script.md（或 scripts/demo_run.md）固定演示路径：选患者 → 采集 → 计划 → 预警 → 审核 → 报告
- UI 最小增强仅为演示服务：展示 citations 折叠区（doc_id/page 至少）、审计字段（request_id/session_id/state_version）、HITL 操作区
- 文档资产：docs/ 一页架构图（Mermaid）+ 指标表（来自 eval/report.md）

合规与安全（不得违反）：
- 不诊断不处方，不替代医嘱；不得输出隐私字段

验收标准（必须可验证）：
- 按 README 在 5 分钟内跑通 demo（假设已装 Python 或 Docker）
- Demo 过程中能看到：citations + 审计字段 + HITL 三件套

交付物：
- README + demo_script + 架构图/指标表 +（可选）2-3 张截图
```

### 你如何审核验收（逐步行动指南）

1) **按 README“从零跑起”（严格计时）**
- 从全新终端按 README 执行一键运行步骤
- **期望**：5 分钟内能启动服务并进入 Demo（允许首次依赖安装占用时间，但步骤必须清晰可复现）

2) **照 demo_script 走完整流程**
- 严格按 `docs/demo_script.md`：选患者 → 采集 → 计划 → 预警 → 审核 → 报告
- 每一步都确认 UI/接口给出的下一步动作明确，不需要猜

3) **验收“三件套”在演示中可见**
- **citations**：折叠区能看到 doc_id/page（最好还能展开看更多字段）
- **审计字段**：request_id/session_id/state_version 可见
- **HITL**：能实际操作 approve/reject/replan 等动作，并看到系统状态变化

4) **验收“面试官最常问三件事”**
- 数据从哪来：README 明确写 `domain/materials/`，版本/来源/限制
- 合规怎么做：README/文档固定声明“非临床演示、不诊断不处方、需人工审核”
- 如何证明质量：README/文档能指到 `eval/report.md` 与关键指标

---

## 日常小迭代提示词模板（每次 15–45 分钟一个小步）

```text
请在不破坏既有合同（State / API / Eval / Citations）与《慢性病随访Agent项目蓝图》的前提下，完成下面一个小迭代。

本次目标（只做这一件事）：
<用一句话描述，例如：为 Planner 增加“检索不到则降级为澄清问题”的门控>

允许改动的文件范围（禁止跨目录顺手重构）：
- <例如：agent/nodes/planner.py>
- <例如：rag/pipeline/*>
- <例如：tests/test_planner.py>

合同约束（不可破坏，只能扩展）：
- State/API/citations 保持兼容；如需新增字段，必须同步 state_version 并更新相关 schema/test。

合规与安全硬约束（不得违反）：
- 不诊断不处方，不替代医生医嘱
- 关键建议必须带 citations（无引用则降级为“不确定/需人工确认/先澄清”）
- 高风险必须 HITL（next_action=HUMAN_REVIEW）
- 输出不得包含隐私字段（姓名/手机号/身份证/精确地址等）

验收标准（必须可自动验证）：
- <要跑的命令，例如：python -m pytest tests/test_planner.py>
- <要通过的用例，例如：eval/cases.jsonl 中 case_id=xx>
- <必须出现/保持的字段，例如：citations 非空、next_action 合法>

交付物（必须给出）：
- 代码改动
- 相关单测/用例更新（如涉及）
- 简短说明：改了什么、如何验证（列出命令/步骤）
```

