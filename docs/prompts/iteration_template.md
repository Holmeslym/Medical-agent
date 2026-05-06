# 日常小迭代提示词模板（每次 15–45 分钟一个小步）

> 已与其它阶段提示词统一归并到 `docs/prompts/PROMPTS_ALL_STAGES.md`。
> 建议以后直接复制其中的 “日常小迭代提示词模板” 使用，避免多份模板漂移。

请在**不破坏既有合同（State / API / Eval / Citations）**与《慢性病随访Agent项目蓝图》（含 **Executor 节点**、**bge-m3 本地 dense+sparse Hybrid**、§4.2.3a 分块）的前提下，完成下面一个小迭代。

## 本次目标（只做这一件事）
<用一句话描述，例如：为 Planner 增加“检索不到则降级为澄清问题”的门控>

## 允许改动的文件范围（禁止跨目录顺手重构）
- <例如：agent/nodes/planner.py>
- <例如：rag/pipeline/*>
- <例如：tests/test_planner.py>

## 验收标准（必须可自动验证）
- <要跑的命令，例如：python -m pytest tests/test_planner.py>
- <要通过的用例，例如：eval/cases.jsonl 中 case_id=xx>
- <必须出现/保持的字段，例如：citations 非空、next_action 合法>

## 合规与安全硬约束（不得违反）
- 不诊断不处方，不替代医生医嘱
- 关键建议必须带 citations（无引用则降级为“不确定/需人工确认/先澄清”）
- 高风险必须 HITL（next_action=HUMAN_REVIEW）
- 输出不得包含隐私字段（姓名/手机号/身份证/精确地址等）

## 交付物（必须给出）
- 代码改动
- 相关单测/用例更新（如涉及）
- 简短说明：改了什么、如何验证（列出命令/步骤）

