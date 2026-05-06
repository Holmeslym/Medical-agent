# 01 知识库（RAG）｜上海高血压单病种

## 范围

- **唯一主病种**：**高血压（原发性，社区管理语境）**  
- **地域**：上海（社区健康服务、家庭医生签约、分级诊疗叙事）  
- **语言**：**中文**（可分发演示稿 + 官方 PDF 自行下载）

## 当前文件清单（6 份，与 `材料清单_高血压PoC.md` 一致）

### `guidelines/`（3）

1. `国家卫健委_WS_T_872-2025_基层高血压防治管理标准_官方获取说明.md` — 官方 PDF 链接与入库 `doc_id`：`kb_ws_t872_2025`（下载后）  
2. `上海地区高血压随访与监测要点_演示知识库.md` — 原创演示整合，`doc_id`：`kb_sh_htn_followup_demo`  
3. `高血压危险信号与就医分流_演示.md` — 风险与分流话术，`doc_id`：`kb_htn_red_flags_demo`

### `community_norms/`（1）

4. `上海市社区高血压签约随访与上下转诊要点_演示.md` — `doc_id`：`kb_sh_community_contract_demo`

### `patient_education/`（2）

5. `高血压患者居家血压测量与记录_科普演示.md` — `doc_id`：`kb_patient_hbpm_demo`  
6. `高血压生活方式与长期管理_科普演示.md` — `doc_id`：`kb_patient_lifestyle_demo`

## 入库元数据（约束）

- 解析产出：`doc_id/page/bbox/block_type/source_hash/parser_version`  
- payload 至少：`source`（guideline_demo_cn / community_norm / patient_education / guideline_pdf）、`disease`：`htn`、`region`：`shanghai`（演示稿建议填写）
