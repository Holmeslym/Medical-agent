# 03 评测与对照｜上海高血压（10 case）

## 文件

- `cases/htn_cases.jsonl`：10 条合成案例，`region: shanghai`，`locale: zh`，诊断字段为中文「高血压」等  
- `gold/htn_gold.jsonl`：期望风险等级、HITL、`expected_citations.doc_id` 与 **`01_知识库` + `02_多模态`** 中定义的 `doc_id` 对齐  
- `metrics/metrics_definition.md`：指标口径

## 引用 `doc_id` 集合（评测对齐）

- `kb_sh_htn_followup_demo`、`kb_htn_red_flags_demo`、`kb_sh_community_contract_demo`  
- `kb_patient_hbpm_demo`、`kb_patient_lifestyle_demo`  
- `kb_ws_t872_2025`（用户下载官方 PDF 并入库后，金标中高风险用例可命中）  
- `mm_table_bp_log_demo`、`mm_table_targets_schedule_demo`

## 维度

- 检索 TopK 是否覆盖目标 `doc_id`  
- 关键建议是否带 citations  
- 高风险是否 HITL；禁诊断/处方措辞
