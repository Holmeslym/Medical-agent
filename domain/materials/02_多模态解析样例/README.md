# 02 多模态解析样例｜上海高血压（中文）

目标：用**最少文件**覆盖数字文本、表格、流程示意与**扫描 PDF 自建路径**；全部为 **中文**，服务高血压慢病随访演示。

## 清单（5 份 + 说明 1，与 `材料清单_高血压PoC.md` 一致）

| 类型 | 文件 | 说明 |
|------|------|------|
| 数字版 | `digital_pdf/高血压管理_数字版文本样例_含标题表格.md` | 可复制文本 + 标题 + 表格；`doc_id`：`mm_digital_htn_md_demo` |
| 扫描版 | `scanned_pdf/扫描版样例制作说明.md` | 指导从数字稿打印扫描生成 PDF；成品 `doc_id`：`mm_scanned_htn_demo_01` |
| 表格 | `tables/高血压血压目标与随访频次表_演示.md` | `mm_table_targets_schedule_demo` |
| 表格 | `tables/家庭血压监测记录空表_演示.md` | `mm_table_bp_log_demo` |
| 流程/图 | `figures/高血压自我管理流程_文字流程图_演示.md` | 可无图注，用于 VLM/图述测试；`mm_figure_selfcare_flow_demo` |

> **PDF 二进制**：请按 `scanned_pdf` 说明本地生成；**国家卫健委 WS/T 872 PDF** 下载后放入 `01_知识库/guidelines/` 供数字解析与引用金标。

## 质量要点（与蓝图 §4.2 对齐）

- 至少 1 份含**多级标题 + 表格**（本目录 `digital_pdf` md 已满足文本路径）  
- 扫描 PDF 本地自建 1 份以上，验证 OCR 置信度  
- 1 份**流程示意**用于按需图述门控
