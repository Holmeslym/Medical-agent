# 一、==医疗智能体项目蓝图

## ==需求分析报告

> 现在把注意力转移到医疗慢性病随访项目上，第一步是用企业级智能体项目工程开发的标准进行需求分析，给出需求报告。

**医疗慢性病随访多智能体系统（Chronic Disease Follow-up Multi-Agent System）**  
**企业级智能体项目需求报告（Requirements Report）**  

**版本**：V1.0（简历项目专用，企业级工程标准版）  
**作者**：转型AI Agent工程师  
**日期**：2026年4月  
**项目目标**：为上海医疗AI Agent岗位投递打造生产级可落地的Demo，采用 **LangGraph StateGraph 作为唯一编排层**（状态机驱动、可中断、可审计），匹配上海卫健委2026年医学AI指挥舱、MaaS平台及慢性病防治规范要求。

### 1. 项目概述（Project Overview）

- **项目名称**：慢性病随访多智能体系统（简称：CDF-Agent）
- **项目类型**：企业级垂直领域多智能体应用（Multi-Agent System）
- **核心价值**：将传统人工随访流程转化为自主、可审计、闭环的AI Agent工作流，实现“患者数据采集 → 个性化随访计划生成 → 执行跟踪 → 风险预警 → 结构化报告”全链路自动化，显著降低医生文书负担、提升患者依从率。
- **适用场景**：上海三甲/社区医院慢性病管理（糖尿病、高血压、慢阻肺等），可直接对接HIS/EMR系统模拟。
- **项目定位**：简历核心项目，体现“业务流程理解 + Agent工程迁移能力 + 高监管场景合规落地”，目标岗位：医疗AI智能体工程师 / 数字化员工 / 临床决策支持产品经理。

### 2. 市场与行业背景（Market & Industry Context）

- **政策驱动**：上海市2026卫生健康工作要点明确建设“医学AI指挥舱”和MaaS平台，国家人工智能应用中试基地（中山医院）重点布局慢性病智能体应用。国务院“人工智能+”行动将慢病管理列为优先场景。
- **市场规模**：2026年中国医疗AI解决方案市场突破220亿元，Agentic AI（自主工作流）占比快速提升。到2030年，50%的等级医院将部署AI Agent，慢性病随访场景渗透率最高。
- **行业痛点**：慢性病患者超3亿，老龄化加速，基层医生短缺，随访依从率传统方式<60%，医生手动病历/随访耗时占工作量30-50%。
- **商业价值**：预计可实现医生时间节省30%以上、患者依从率提升25-40%，符合医保数字疗法支付趋势。

### 3. 用户画像与核心痛点（User Personas & Pain Points）

**主要用户**：

1. **患者/家属**（居家慢病管理）：年龄偏大、数字化能力弱，需要简单对话、个性化提醒。
2. **社区/全科医生**（随访执行者）：工作量大，需要自动生成报告、异常预警、减少重复劳动。
3. **医院/医保管理者**（后台监督）：需要可审计日志、合规报告、风险统计。

**核心痛点**：

- 患者：忘记服药/复查、方案难懂、数据孤岛。
- 医生：手动采集+记录耗时、异常发现滞后、报告格式不统一。
- 机构：数据隐私合规压力大（个人信息保护法）、随访质量难量化、监管审计难追溯。

### 4. 功能需求（Functional Requirements）

采用MoSCoW优先级（Must/Should/Could/Won't）：

**Must-have（核心闭环，必实现）**：

- 多轮对话采集患者健康数据，构建结构化档案（JSON）。
- 基于RAG + 慢性病指南生成个性化随访计划（用药、饮食、复查、运动）。
- 智能提醒与执行跟踪（服药/复查依从性记录）。
- 风险预警与异常自动上报（血糖/血压阈值 + LLM推理）。
- 一键生成结构化随访报告（Markdown/PDF，含医生审核建议）。

**Should-have（强烈推荐）**：

- 多Agent协作分工（Intake Agent + Planner Agent + Executor Agent + Risk Alert Agent + Reporter Agent）。
- LangChain RAG检索国家/上海慢性病防治规范 + 公开数据集。
- Human-in-the-Loop（医生审核节点，可中断流程）。

**Could-have（简历扩展）**：

- 可穿戴设备数据模拟接入。
- 随访效果趋势可视化（Streamlit仪表盘）。
- 多语言/语音适老化支持。

**Won't-have（本次Demo范围外）**：

- 真实医院HIS系统对接、真实NMPA医疗器械备案。

### 5. 非功能需求（Non-Functional Requirements）

- **性能**：单轮响应<3秒，支持多轮对话记忆。
- **可扩展性**：模块化设计，易适配其他慢病类型或金融场景（同一LangGraph框架）。
- **安全性与合规**（最高优先级）：
  - 数据匿名化 + 隐私脱敏（个人信息保护法）。
  - 每步输出强制引用RAG来源 + “AI辅助，需人工最终审核”标注。
  - 完整审计日志（LangSmith Trace + 时间戳）。
  - Human-in-the-Loop强制审核节点。
- **可观测性**：集成LangSmith，生成Trace、Token消耗、决策路径报告。
- **用户体验**：纯中文自然对话，适老化界面（大字体 + 语音输入模拟）。
- **技术栈约束**：OpenRouter（统一模型网关：**DeepSeek** 文本推理 + **Qwen-VL** 入库图述，模型 id 配置化）+ **本地 `BAAI/bge-m3`（`FlagEmbedding`）稠密+稀疏向量，Hybrid 检索与 Qdrant 向量定义对齐** + LangGraph（状态机编排）+ LangChain（Modular RAG）+ Qdrant（单机向量库）+ FastAPI（后端API）+ Streamlit（前端演示）+ APScheduler/BackgroundTasks（异步提醒简化版）+ LangSmith（可观测性）+ Docker（部署）。

### 6. 成功指标与评估标准（Success Metrics）

**技术指标**：

- 计划生成准确率（与指南匹配）：>90%
- 幻觉率（无来源输出）：<5%
- 端到端流程成功率：100%（含Human-in-the-Loop）

**业务KPI（简历核心亮点）**：

- 随访依从率模拟提升：≥25%
- 医生文书时间节省模拟：≥35%
- 风险预警及时率：100%

**评估方法**：10个测试Case（正常/异常/边缘）+ Eval报告 + LangSmith Trace截图。

### 7. 假设、依赖与风险（Assumptions, Dependencies & Risks）

- **假设**：使用公开慢性病指南 PDF 和模拟患者数据；LLM 与 VLM 经 **OpenRouter** 调用（默认文本 **DeepSeek**）；**嵌入与 Hybrid 检索不向 OpenRouter 取 embedding**，统一使用 **本地 `bge-m3`** 输出稠密+稀疏并与 Qdrant 对齐。
- **依赖**：LangGraph 0.2+、LangChain 最新版、**FlagEmbedding**（或等价官方 **`BAAI/bge-m3`** 推理栈）、**PyTorch**（CPU 可跑 Demo，GPU 可选加速入库）、**Qdrant Client/Server 版本需支持命名稠密向量 + 稀疏向量 Hybrid 查询**、LangSmith 账号（免费追踪）。
- **风险及缓解**：
  - 幻觉风险 → RAG强制 + Few-shot Prompt + “不确定时请求补充”机制。
  - 合规风险 → 所有输出标注“演示项目，非临床使用”。
  - 时间风险 → 采用模块化LangGraph骨架，1周内完成MVP。

### 8. 附录

- **参考文档**：上海市2026卫生健康工作要点、《中国慢性病防治规范（2025版）》、国家人工智能应用中试基地慢性病场景要求。
- **下一阶段**：完成LangGraph通用代码骨架 → Prompt模板填充 → RAG知识库构建 → LangSmith集成 + Eval报告。

**本需求报告已严格按照企业级AI Agent项目工程标准（需求定义 → 架构可追溯 → 合规先行 → 量化评估）编制**，可直接放入GitHub README，作为简历项目的技术背书。

这份报告是整个项目的“工程级起点”。下一步我将根据这份需求报告，立即给你**LangGraph通用代码骨架（已适配慢性病随访节点）** + **医疗专用Prompt模板** + **RAG加载脚本**。

是否现在就输出代码部分？或者需要我先调整报告的某个章节（例如增加更多量化指标或特定慢病类型）？请直接告诉我，我们立刻进入开发执行阶段！

## ==方案设计

> 下一步是用企业级智能体项目工程开发的标准进行方案设计，给出方案设计报告。

**医疗慢性病随访多智能体系统（Chronic Disease Follow-up Multi-Agent System）**  
**企业级智能体项目方案设计报告（Solution Design Report）**

**版本**：V1.0（简历项目专用，企业级工程标准版）  
**作者**：转型AI Agent工程师  
**日期**：2026年4月  
**对应需求报告**：V1.0《慢性病随访多智能体系统需求报告》  
**项目目标**：基于 **LangGraph StateGraph（唯一编排层）** 构建生产级可演示的闭环多智能体系统（以“多角色节点 + 条件路由”实现协作），严格满足上海卫健委2026年医学AI指挥舱、MaaS平台及《上海市社区健康管理工作规范——慢性病综合防治（2025年版）》要求，体现跨监管场景的工程迁移能力。

### 1. 方案概述（Solution Overview）

- **方案名称**：基于LangGraph的慢性病随访多智能体闭环系统（CDF-Agent）
- **设计原则**（企业级标准）：
  - **状态机驱动**：使用LangGraph将业务流程显式建模为有向图，确保可追溯、可中断、可审计。
  - **模块化与复用**：同一核心框架适配医疗与金融场景（仅改Prompt、RAG知识库、领域Tool）。
  - **合规先行**：Human-in-the-Loop + 强制来源引用 + 隐私脱敏 + “AI辅助”标注。
  - **可观测性**：全流程集成LangSmith，提供Trace、Token消耗、决策路径报告。
  - **生产就绪**：支持检查点（checkpointing）、异步执行、Docker部署。
- **核心价值**：实现“患者数据采集 → 个性化计划生成 → 执行跟踪 → 风险预警 → 结构化报告”全闭环，模拟随访依从率提升25%以上、医生文书时间节省35%以上。
- **技术路线**：LangGraph（主编排/唯一编排层）+ LangChain Modular RAG + Qdrant（单机向量库；**bge-m3 稠密+稀疏 Hybrid**）+ OpenRouter（**DeepSeek** 对话/规划 + **Qwen-VL** 可选图述）+ **本地 bge-m3（嵌入与 Hybrid，不经 OpenRouter）**。

### 2. 系统架构设计（System Architecture）

采用 **分层 + 状态机架构**（以 LangGraph 将业务流程显式建模为可审计工作流）：

**高层架构**（Mermaid描述，简历中直接使用）：

```mermaid
graph TD
    A[用户/患者输入] --> B[Intake Agent<br>数据采集 + 结构化档案]
    B --> C[Orchestrator<br>任务分解 & 路由]
    C --> D[Planner Agent<br>Modular RAG生成随访计划]
    D --> E[Executor Agent<br>提醒跟踪 + 依从性记录]
    E --> F[Risk Alert Agent<br>阈值 + LLM推理预警]
    F --> G[Reporter Agent<br>结构化报告生成]
    G --> H[Human Review<br>医生审核节点]
    H --> I[输出: PDF报告 + 日志]
    subgraph "共享层"
        J[LangGraph State + Memory<br>Checkpointer持久化]
        K[LangSmith 可观测性]
        L[RAG知识库 + Tools]
    end
```



**分层说明**：

- **感知层**：用户输入 + RAG检索（慢性病指南、公开数据集）。
- **规划与执行层**：多角色节点协作（LangGraph 节点=角色，统一由 StateGraph 编排）。
- **控制层**：Orchestrator（Supervisor）负责动态路由与条件分支。
- **输出与审计层**：报告生成 + 完整日志 + Human-in-the-Loop。
- **共享基础设施**：Typed State（domain_data、messages、rag_context、metrics）；**运行态与多轮会话的权威持久化**统一为 **LangGraph Checkpointer**（SQLite/Postgres 均可）；**长期医学知识**在 **Qdrant 向量库**。**Redis 不作为 MVP 必备**：仅当需要分布式锁、跨进程限流或横向扩展缓存时再引入，避免与「Checkpointer 即单一真相来源」的实现叙事冲突。

**为什么选择LangGraph**：支持条件边、循环、Human-in-the-Loop中断、时间旅行调试，完美适配医疗严格流程的可审计要求。

### 3. 核心模块设计（Core Modules）

1. **Intake Agent**（采集节点）
  - 功能：多轮对话采集症状、用药史、近期指标，输出结构化JSON档案。  
  - 实现：Prompt驱动 + 结构化输出解析。
2. **Planner Agent**（规划节点）
  - 功能：RAG检索《上海市社区健康管理工作规范——慢性病综合防治（2025年版）》等指南，生成个性化随访计划（用药、饮食、复查时间表）。  
  - 实现：Few-shot Prompt + 来源强制引用。
3. **Executor Agent**（执行节点）
  - 功能：模拟定时提醒、记录患者反馈、更新依从性状态。  
  - 实现：状态机循环边 + 简单Tool（日期计算）。
4. **Risk Alert Agent**（预警节点）
  - 功能：阈值规则 + LLM推理，检测异常并触发警报。  
  - 实现：自定义Tool（血糖/血压风险计算）+ 条件路由到Human Review。
5. **Reporter Agent**（报告节点）
  - 功能：聚合全流程数据，生成Markdown/PDF随访报告（含建议、来源、AI辅助标注）。  
  - 实现：结构化Prompt + PDF生成Tool。

**Orchestrator**：使用LangGraph conditional_edges实现动态路由（e.g. 风险高 → Human Review）。

#### 3.1 Human-in-the-Loop 状态转移（编码与面试固定口径）

> **原则**：审核是显式中断点；`review_decision` 写入后由 **conditional_edges** 决定下一跳，禁止在 UI 或 API 中“悄悄改 State”绕过图。

**触发进入 Human Review 的典型条件**（可并存，按优先级短路）：

- **Risk** 节点判定高风险 / 需复核；或 **Reporter** 已生成待签发报告，流程策略要求「报告必经审核」。

**审核结论与下一节点（MVP 推荐）**：

| `review_decision.action` | 含义 | 下一跳（LangGraph） | `next_action`（示意） |
|--------------------------|------|---------------------|------------------------|
| `approve` | 通过 | **END**（归档本轮；会话可保留只读） | `idle` / `completed` |
| `reject` | 退回补充信息 | **Intake**（补采集；向 `messages` 注入系统/医生注记） | `collect_more` |
| `reject_replan` | 退回重规划 | **Planner**（保留已核准的 profile/vitals，重跑 RAG 计划） | `replan` |
| `escalate` | 转人工（院内容服/上级医师） | **END**（自动化侧结束） | `manual_handoff` |

**边关系示意**（与面试白板一致即可）：

```mermaid
flowchart TD
  Risk[Risk Alert] -->|需复核| H[Human Review 中断]
  Rep[Reporter] -->|待签发| H
  H -->|approve| END1[END 归档]
  H -->|reject| Int[Intake]
  H -->|reject_replan| Pln[Planner]
  H -->|escalate| END2[END manual_handoff]
```

**审计要求**：每次 `human_review` API 调用必须落 **审计表**（见 §4.0.E），记录 `action`、操作者角色、`request_id`、前后 `state_version`。

### 4. 技术栈与实现细节（Tech Stack & Implementation）

- **大模型调用**：OpenRouter（统一中间商 API；文本可切换 DeepSeek / 通义千问 / Kimi 等；**VLM 固定从 Qwen-VL 族选型**，见 §4.2.1a）
- **LLM（文本）**：DeepSeek（医疗场景优化，国产合规优先）
- **VLM（视觉，仅入库图述）**：OpenRouter 上的 **Qwen-VL** 系列（`OPENROUTER_VLM_MODEL`）
- **嵌入与 Hybrid 检索**：**本地 `BAAI/bge-m3`**（推荐 **`FlagEmbedding`**：`encode` 同时返回 **dense** + **sparse / lexical_weights**）；**不向 OpenRouter 请求 embedding**，保证入库与查询同一编码器、词法通道与向量通道一致。
- **Agent编排**：LangGraph StateGraph（唯一编排层）
- **RAG**：LangChain + 单机版 Qdrant（加载慢性病指南 PDF + 公开 MIMIC 简化数据集；**Hybrid Search 使用 bge-m3 自带稠密+稀疏，与 Qdrant 向量配置对齐**；采用 Advanced / Modular RAG）
- **Tools**：自定义Python Tool（风险计算、报告生成、日历模拟）
- **Web 服务框架**：FastAPI（APIRouter 分模块，完整 OpenAPI 文档）
- **前端演示**：Streamlit（患者/医生双视图仪表盘）
- **Async（简化版）**：APScheduler 或 FastAPI BackgroundTasks（提醒/定时模拟；需要队列、重试与幂等时再升级 Celery）
- **可观测性**：LangSmith（Trace导出、Eval指标）
- **开发环境约束**：开发阶段使用 **conda 虚拟环境**（便于快速迭代与依赖隔离）；部署阶段才使用 **Docker**（可复制、一键演示）。
- **部署**：Docker
- **记忆机制**：LangGraph Checkpointer（持久化）+ Vector Store（长期知识）

**代码复用策略**：核心StateGraph骨架通用，仅替换Prompt模板、RAG文档路径、领域Tool。

### 4.0 AI协作开发最低充分约束（必须遵守）

> 目标：将“蓝图”升级为 **Cursor/AI 协作开发的核心约束文档**。以下内容是后续实现各模块时的**唯一真相（Single Source of Truth）**：目录结构、状态字段、API 合同、RAG 模块接口与 Qdrant Schema 均以本节为准。

#### A. 仓库目录结构（建议固定）

```text
.
├── app/                          # FastAPI 应用入口
│   ├── main.py                   # create_app() / include_routers / OpenAPI
│   ├── api/                      # APIRouter 分模块
│   │   ├── patients.py
│   │   ├── sessions.py
│   │   ├── plans.py
│   │   ├── reports.py
│   │   └── admin_audit.py
│   ├── core/                     # 配置、依赖注入、日志、OpenRouter Client
│   │   ├── config.py
│   │   ├── llm_client.py
│   │   ├── security.py           # 演示态：多租户解析 + Bearer/API Key + 角色
│   │   └── deps.py
│   ├── schemas/                  # Pydantic 请求/响应 Schema（对外合同）
│   │   ├── patient.py
│   │   ├── session.py
│   │   ├── plan.py
│   │   └── report.py
│   └── services/                 # 业务服务（不含编排）
│       ├── followup_service.py
│       └── audit_service.py
├── agent/                        # LangGraph 编排（唯一编排层）
│   ├── graph.py                  # build_graph() / compile(checkpointer=...)
│   ├── state.py                  # Typed State（字段契约）
│   ├── nodes/                    # 节点=角色（Intake/Planner/Executor/Risk/Reporter/HITL）
│   ├── prompts/                  # Prompt 模板（按角色拆分）
│   └── tools/                    # Python Tools（风险计算/报告生成/日历模拟）
├── rag/                          # Modular RAG（独立可测）
│   ├── ingest/                   # 多模态解析与入库
│   ├── pipeline/                 # rewrite/retrieve/rerank/compress
│   └── qdrant_schema.py
├── workers/                      # 异步任务（提醒模拟）
│   ├── scheduler.py              # APScheduler（推荐：简化版）
│   └── tasks.py                  # BackgroundTasks / 任务函数（必要时可迁移到 Celery）
├── ui/                           # Streamlit（患者/医生双视图）
│   └── streamlit_app.py
├── docker-compose.yml            # qdrant + api（demo；需要队列时再加 broker）
├── .env.example                  # 必填环境变量清单
└── README.md                     # 一键运行 + Demo 截图/视频
```

**文档与领域资产（与代码目录并列；详见 `docs/README.md`）**：

```text
docs/                             # 开发流程、State/API 合同、阶段 prompts（docs/prompts/）
domain/                           # 领域背书：数据字典、业务流、合规 + materials（RAG/评测素材）
慢性病随访Agent项目蓝图.md
面试说明_CDF-Agent慢病随访智能体.md
```

#### B. LangGraph Typed State（字段契约 + 节点读写边界）

**原则**：节点之间只通过 `State` 传递；任何临时变量必须落到 `State` 的既定字段中，禁止“随手加字段”导致协作漂移。

**State 最小字段（MVP 必含）**：

| 字段 | 类型（建议） | 说明 |
|------|--------------|------|
| `messages` | `list[ChatMessage]` | 多轮对话历史（患者/医生/系统） |
| `patient_id` | `str` | 患者唯一标识（演示可用 uuid） |
| `patient_profile` | `dict` | 基本信息 + 既往史 + 合并症（结构化） |
| `vitals` | `dict` | 关键指标（血压/血糖/HbA1c/体重等） |
| `medications` | `list[dict]` | 用药清单与依从性线索 |
| `followup_plan` | `dict` | 随访计划（时间表/项目/阈值/教育内容） |
| `adherence` | `dict` | 执行与打卡（服药/复查/运动） |
| `risk_flags` | `dict` | 规则 + LLM 推理后的风险分层结果 |
| `rag_context` | `list[dict]` | 检索命中文档块（含引用元数据） |
| `citations` | `list[dict]` | 引用清单（doc_id/page/bbox/source_hash） |
| `metrics` | `dict` | token、耗时、召回数、rerank 分数等 |
| `errors` | `list[dict]` | 节点错误与恢复信息（可审计） |
| `next_action` | `str` | 下一步动作（路由/界面提示） |

**节点读写边界（MVP 约束）**：

| 节点 | 读（read） | 写（write） |
|------|------------|-------------|
| Intake | `messages`, `patient_profile`, `vitals`, `medications` | 更新 `patient_profile/vitals/medications` |
| Planner（RAG） | `patient_profile/vitals/medications` | 写 `rag_context/citations/followup_plan` |
| Executor | `followup_plan` | 写 `adherence/next_action`（并触发提醒任务：APScheduler/BackgroundTasks） |
| Risk | `vitals/medications/adherence/rag_context` | 写 `risk_flags/next_action`（高风险 → HITL） |
| Reporter | `patient_profile + followup_plan + adherence + risk_flags + citations` | 写 `report`（并落审计） |
| Human Review | `report/risk_flags/citations` | 写 `review_decision` 并路由后续 |

> 注：`report`、`review_decision` 可作为 `State` 的扩展字段，但必须在 `agent/state.py` 中集中定义并版本化（`state_version`）。

#### C. FastAPI 端点清单（最小可用合同）

**原则**：UI 只调用 API；API 只调用 LangGraph 编排入口（不要在 UI 里直连 graph）。

**最小端点（MVP 必含）**：

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/v1/sessions` | 创建会话（绑定 patient_id，可选 role） |
| `POST` | `/api/v1/sessions/{session_id}/message` | 发送一条消息，驱动 LangGraph 跑一步或跑到稳定点 |
| `GET` | `/api/v1/sessions/{session_id}` | 获取当前 `State` 摘要（供 UI 展示） |
| `POST` | `/api/v1/sessions/{session_id}/human_review` | 医生审核通过/退回/转人工（HITL） |
| `GET` | `/api/v1/patients/{patient_id}/summary` | 患者摘要卡（结构化） |
| `GET` | `/api/v1/reports/{report_id}` | 获取报告（Markdown/PDF 元数据） |
| `GET` | `/api/v1/admin/audit/traces` | 审计查询（演示级：列表/过滤） |

**请求/响应 Schema（约束）**：

- **所有响应必须返回**：`request_id`、`session_id`、`state_version`、`updated_at`，便于前后端协作与审计。
- **`/message` 响应必须包含**：`assistant_message`（给 UI 展示）+ `citations`（可折叠展示）+ `next_action`（按钮提示）。

#### D. Modular RAG 模块接口 + Qdrant Schema（固定）

**原则**：RAG 作为独立包，可单测、可替换、可观测；每个模块必须有独立函数/类与日志埋点。

**模块接口（函数签名建议）**：

```python
# Module: Query Rewrite
def rewrite_query(user_query: str, patient_context: dict) -> str: ...

# Module: Hybrid Search
def hybrid_retrieve(query: str, *, filters: dict, top_k: int) -> list[dict]: ...

# Module: Reranker
def rerank(query: str, candidates: list[dict], top_k: int) -> list[dict]: ...

# Module: Contextual Compression
def compress_context(query: str, chunks: list[dict], max_tokens: int) -> tuple[str, list[dict]]: ...
```

**Qdrant Collection 约束（MVP）**：

- collection：`guidelines`（指南块）、`mimic_notes`（MIMIC 简化病例块，可选）
- payload 必含字段（入库缺一不可）：
  - `doc_id`, `page`, `bbox`, `block_type`, `source_hash`, `parser_version`
  - `source`（`guideline_pdf` / `mimic`），`disease`（如 `t2dm`/`htn` 可选）
- **向量块血缘（与 §4.2.3a 对齐，强烈建议）**：`chunk_id`（uuid）、`parent_ir_block_id`（解析 IR 内序号或稳定 hash）、`chunk_index`（同一 IR 下子块序号）、`section_path`（JSON 或与 IR 一致）；便于引用、相邻块扩展与排错。
- **可选**：`source_chunk_hash`（归一化文本 hash，用于去重）、`is_table_row_slice`（bool）
- **Hybrid Search（固定实现，唯一真相）**：
  - **编码器**：本地 **`BAAI/bge-m3`**（`FlagEmbedding` 等官方推荐调用方式），对 **chunk 文本** 与 **查询文本** 使用 **同一模型、同一套参数** 编码，**同时得到稠密向量与稀疏权重**（sparse / lexical_weights）；**不另建外置 BM25 索引**，避免与向量字段语义割裂。
  - **Qdrant 对齐**：
    - Collection 使用 **命名稠密向量**（如向量名 `dense`）+ **稀疏向量**（如名 `sparse`）；**Qdrant Server/Client 版本须支持 Hybrid（dense + sparse）检索**（以当前 Qdrant 文档为准）。
    - **稠密维度**：与 **`bge-m3` 官方 dense 输出维度一致**（默认 **1024**；若升级模型或特殊 checkpoint，以 **`rag/qdrant_schema.py` 中单一定义为准**，建库、upsert、query 三处禁止硬编码不一致）。
    - **稀疏向量**：将 `bge-m3` 返回的稀疏表示 **映射为 Qdrant 要求的稀疏索引与权重格式**（索引空间与 collection `sparse` 定义一致）；入库与检索必须使用 **同一映射函数**。
  - **融合策略**：优先 **Qdrant 原生 Hybrid 查询 API**（dense + sparse 加权或内置融合）；若客户端分两次查询，则对两路 Top-K 做 **RRF**，但 **两路结果必须均来自本机 bge-m3**，不得混用其他稀疏通道。

#### E. 业务与审计持久化（SQLite / Postgres，推荐写死口径）

> **目标**：向量库 + Checkpointer 只解决「知识与图状态」；**患者主数据、报告成品、审计追溯**必须落在**关系型存储**，简历上才能理直气壮讲「可审计」。

**Demo 推荐（零运维）**：

- **SQLite** 单库文件（如 `data/app.db`），与仓库 `.gitignore` 隔离；Docker 演示可用 volume 挂载。
- **LangGraph Checkpointer**：**SqliteSaver** 与业务库 **分文件**（如 `data/checkpoints.db`），避免与业务表混在同一连接里争抢迁移；或 **同库不同表前缀** 亦可，但须在 README 标明。

**生产/进阶（贴近真实医院后台）**：

- **PostgreSQL** 承载同一套表结构 + **PostgresSaver**（Checkpointer）；连接串走环境变量。

**最小表/集合职责（逻辑模型）**：

| 存储 | 内容 | 说明 |
|------|------|------|
| **Qdrant** | 指南/病例块向量 + payload | 已定义；不负责业务事务 |
| **Checkpointer DB** | `thread_id` / `checkpoint` / channel blobs | LangGraph 时间旅行、中断恢复 |
| **业务库** | `tenants`、`patients`、`sessions`（元数据）、`reports`（Markdown/PDF 路径或正文）、`audit_events`（**追加写**）、可选 `api_keys`（哈希存储演示密钥） | `audit_events` 建议字段：`tenant_id`、`request_id`、`session_id`、`actor_role`、`action`、`resource`、`payload_json`、`state_version`、`created_at` |

**报告存哪**：`reports` 表存 `report_id`、`session_id`、`storage_uri`（本地路径 `storage/reports/{id}.md` 或 PDF）、`content_hash`；大对象可只存对象存储路径，Demo 用本地目录即可。

#### F. API 鉴权与多租户（演示态：Bearer / API Key）

> **行业惯例**：即便 Demo 也不建议「裸奔 API」；采用 **多租户隔离 + 角色绑定令牌**，与 UI 三角色对齐，面试可讲清威胁模型边界。

**租户**：

- 每个请求携带 **`X-Tenant-ID`**（UUID 或 slug），与业务行级数据强制关联；Demo 可默认单租户 `default`，仍保留字段以便扩展。

**演示令牌（推荐）**：

- 环境变量预置若干 **Bearer Token** 或 **API Key**（如 `DEMO_TOKEN_PATIENT` / `DEMO_TOKEN_DOCTOR` / `DEMO_TOKEN_ADMIN`），映射到 `{ tenant_id, role }`：`patient` | `doctor` | `admin`。
- FastAPI：`Depends(get_current_principal)`，解析后注入 `principal.role`，在路由内做 **最小权限**（例：仅 `doctor`/`admin` 可 `POST .../human_review`；`patient` 仅可操作本人 `patient_id` 绑定的会话）。

**Streamlit**：`st.session_state["api_token"]` + `X-Tenant-ID` 随 `httpx`/`requests` 发出；角色切换 = 切换预置令牌（演示页可用 selectbox）。

**非目标（MVP 明确不做）**：OAuth2 完整 IdP、国密、细粒度 RBAC 策略引擎；简历中可一句带过「生产可接 OIDC」。

> 以上 **A–F** 各小节是 AI 协作开发的“最低充分约束素材”。后续新增字段/端点/集合必须走“变更记录”，禁止口头修改。

### 4.1 UI交互模块设计（UI/Interaction Module）

> 目标：用**简洁经典**的“工作台”交互形态，覆盖患者/医生/管理者三类用户，并形成可执行的UI开发约束（后续接入LangGraph/FastAPI时仍保持一致）。

#### 4.1.1 终端形态与整体布局（Classic Workbench Layout）

- **统一产品形态**：三角色共享同一套工作台壳（Shell），通过“角色切换”控制可见页面与模块。
- **经典布局骨架（固定）**：
  - **左侧导航**：功能入口（按角色裁剪）
  - **顶部状态条**：当前患者、风险等级、今日待办、搜索、**“详情抽屉”入口**
  - **主工作区**：业务页面（队列/会话/计划/预警/报告/审计）
  - **右侧详情抽屉**：以弹窗/抽屉模拟容器承载（摘要/证据/审核/提醒）

#### 4.1.2 三角色信息架构（IA）与可见性约束（Role-based Visibility）

- **患者/家属（适老化）**：仅暴露“今日任务 + 快速录入 + 对话随访 + 我的计划”
  - 可见导航：`工作台`、`随访会话`、`随访计划`
- **社区/全科医生（随访执行者）**：队列处置与审核优先
  - 可见导航：`工作台`、`随访会话`、`随访计划`、`预警中心`、`报告中心`
- **医院/医保管理者（质控审计）**：指标、审计与导出
  - 可见导航：`工作台`、`预警中心`、`报告中心`、`审计与设置`

#### 4.1.3 核心页面清单（Minimum Pages）

- **工作台（首页）**
  - 医生/管理：队列表格 + 待办概览 + 患者摘要卡
  - 患者：三大入口按钮（今天要做什么/我来汇报一下/问问随访助手）+ 今日任务清单 + 快速录入
- **随访会话**
  - 医生：对话区 + 结构化表单 +（右侧）证据引用/风险卡/审核入口
  - 患者：对话 + 快速录入（单栏降密度）
- **随访计划**
  - 医生：计划清单（时间线/卡片）+ 依从性打卡 + 引用来源
  - 患者：我的计划（单栏降密度）+ 今日打卡
- **预警中心（医生/管理）**：预警列表 + 处置面板 + 过滤/统计
- **报告中心（医生/管理）**：报告列表 + Markdown预览 + 导出/审核区
- **审计与设置（管理）**：指标概览 + 审计检索 + 日志列表 + 导出

#### 4.1.4 关键交互约束（Key Interactions）

- **任务驱动 + 队列处置（医生端主线）**：
  - 默认入口必须为“队列/待办”，医生核心流程不超过3步：选患者 → 补采集/查看摘要 → 生成计划/报告 → 审核通过/退回。
- **右侧详情抽屉（统一承载）**：
  - 触发：顶部状态条“详情抽屉”
  - 内容（医生/管理）：患者摘要、关键指标、风险与证据（RAG引用）、审核与处置按钮
  - 内容（患者）：患者摘要、今日提醒（服药/录入）与下一步建议
  - 实现约束：可用弹窗/容器模拟抽屉（Streamlit可用`dialog`实现）。
- **Human-in-the-Loop（医生审核）**：
  - 在UI上必须存在明确的“审核通过/退回补充/转人工”操作区，并与流程节点（风险预警、最终报告）一一对应。

#### 4.1.5 适老化规范（Patient-friendly UX）

- **字号与触控**：患者端默认大字号、更大按钮、减少信息密度（单栏优先）。
- **输入强约束**：指标录入优先数字输入（带单位、范围校验提示），尽量减少长文本。
- **信息降噪**：患者端不展示“审计/证据/审核”等高复杂模块，仅通过“摘要+任务+录入”闭环。

#### 4.1.6 与后端/智能体的边界（UI Contract）

- UI层只负责：展示、采集、触发（按钮/表单）与状态呈现。
- 智能体/后端负责：LangGraph流程推进、RAG引用生成、风险评估、报告生成、审计日志落库。
- UI开发约束：任何AI生成内容在UI展示时必须包含“AI辅助/需人工最终审核”标注与来源引用区域（可折叠）。

#### 4.1.7 Demo实现落地（Repository Artifact）

- UI演示实现目录：`UI交互/`
  - `UI交互/streamlit_app.py`：三角色工作台壳 + 页面布局 + 详情抽屉（模拟）+ 适老化样式（患者端）
  - `UI交互/README.md`：一键运行说明（`pip install ...` + `streamlit run ...`）

### 4.2 RAG模块方案设计（多模态文档解析 + 知识库构建约束）

> 目标：在“简洁经典”的工程边界内，高效解析**数字版PDF**、**扫描版PDF**、**图片/图表**与常见医疗文本格式，输出可追溯的块级中间表示（IR），并稳定对接 bge-m3 + Qdrant 的检索链路。

#### 4.2.0 多格式支撑评估 & 为何旧版流程图以 PDF 为主轴

**能否支撑声明的多模态？——能，但需按格式分流进同一套 IR：**

| 输入类型 | 进入 IR 的路径（与 §4.2.1 一致） |
|----------|----------------------------------|
| 数字版 PDF | PyMuPDF 检测 → Docling/Unstructured → 表格/图区专项 → IR |
| 扫描版 PDF | PyMuPDF 渲染页图 → PaddleOCR → 块排序 → IR |
| 独立图片 / 扫描页栅格 | **不经 PyMuPDF**（或仅当从 PDF 拆页时已为图像）；**PaddleOCR 整图/分块**；无文字或低置信度可走 **Qwen-VL（OpenRouter）** 图述 → IR |
| docx / html / md / txt 等 | **Docling / Unstructured / 专项解析器（如 python-docx）** 直接抽结构；`page` 可用**伪页码**或 `section_index`，`bbox` 可缺省或用全页占位（须在 payload 标明 `coord_space=normalized`） |
| 图表（PDF 内嵌或独立图） | 裁剪块 + 图注关联；缺图注时 **VLM 一句话图述**（见下） |

**旧流程图只画 PDF 的原因（非能力缺失）：**

1. **行业数据源形态**：院内/公开慢病指南仍以 **PDF** 为主，扫描与数字混排差异最大，PyMuPDF 做“数字/扫描分流”是工程上最关键的分支。  
2. **图示简化**：docx/html/纯图 若全部展开，Mermaid 易臃肿；实现上应在代码层做 **`ingest_router(mime, path)`** 先分流，再汇入**同一 IR 与入库**子图。  
3. **统一终点不变**：无论哪路输入，**必经同一 IR 契约（§4.2.3）→ 分块 → bge-m3 → Qdrant**，检索侧无感。

#### 4.2.1 方案选型（必须保留）

| 角色 | 工具 | 选型原因 |
|------|------|----------|
| 格式路由（代码层必选） | **`ingest_router`：MIME/扩展名** | PDF 走 PyMuPDF 链；Office/Web/纯文本走 Docling/Unstructured；纯图片走 OCR/VLM 链，避免误用 PDF 工具。 |
| 路由与页渲染（PDF） | **PyMuPDF** | 判定“可复制文本/扫描特征”、提取基础元数据、渲染页图供OCR与图块裁剪复用。 |
| 版面解析与阅读顺序（数字PDF + 多格式文档） | **Docling**（或 **Unstructured** `hi_res`） | Layout-aware，适配多栏指南；docx/html 等可直接进同一抽象。 |
| 中文OCR（扫描PDF / 图片） | **PaddleOCR** | 中文医疗扫描件工程成熟；输出置信度，便于质量门控与按需重试。 |
| 表格解析（优先） | **pdfplumber**（+ Camelot 备选） | 数字PDF表格规则清晰时稳定；输出结构化 rows/headers 并保留页码与bbox。 |
| 图表/图片语义化（按需） | **Qwen-VL 系列（经 OpenRouter）** | 从 **Qwen 视觉语言模型族**中选型（见 §4.2.1a）；仅对“图表/流程图/无图注图块/整图无可靠 OCR”生成**短图述（≤60字）**；与文本 LLM 共用网关，便于密钥、计费与限流。 |
| 文本规范化（轻量） | **规则 + 少量词表** | 统一单位/数值范围/项目名（mmHg、mmol/L、HbA1c等），提升召回、去重与可读性。 |

#### 4.2.1a VLM 选型与 OpenRouter 调用约定（固定）

- **网关**：与全项目一致，**仅通过 OpenRouter** 调用 VLM，**禁止**为图述单独走未审计的私有接口（Demo 也需可复现、可关断）。  
- **模型族**：在 OpenRouter 模型目录中选择 **Qwen VL 系列**（命名随平台更新，以当时可用 slug 为准；例如 **`openai/qwen2.5-vl-*`**、**`qwen/qwen2-vl-*`** 等——实现时以环境变量为准，不在蓝图写死易过期 id）。  
- **配置**：`.env` / `config` 中增加 **`OPENROUTER_VLM_MODEL`**、**`OPENROUTER_VLM_MAX_TOKENS`**（建议极小，如 128）、**`VLM_ENABLE`**（总开关）。  
- **与 DeepSeek 分工**：**DeepSeek** 负责对话、规划、报告等**纯文本**推理；**Qwen-VL** 仅负责**入库流水线中的视觉补充**（图述），二者均为 OpenRouter 请求，便于在 LangSmith 中分 tag 观测成本。  
- **触发条件**（与 §4.2.4 对齐）：`block_type=figure` 且无可靠图注、或 OCR 置信度低于阈值、或独立医学示意图；**禁止**对全文跑 VLM。

#### 4.2.2 解析流程图（必须保留：多格式汇流版）

```mermaid
flowchart TB
  subgraph INPUT["输入（多格式）"]
    A1[PDF]
    A2[docx / html / md / txt]
    A3[图片栅格 PNG/JPEG/TIFF]
  end

  subgraph ROUTE0["ingest_router"]
    R0{MIME 或扩展名}
  end

  A1 --> R0
  A2 --> R0
  A3 --> R0

  R0 -->|PDF| B[PyMuPDF: 文本密度 + 页渲染]
  B -->|可复制文本充足| C[Docling/Unstructured: 数字PDF]
  B -->|扫描或低密度| D[PaddleOCR: 页图/块]
  C --> F[表格: pdfplumber + 图区裁剪]
  F --> J[IR: Block List]
  D --> J

  R0 -->|Office/Web/Text| U[Docling/Unstructured/专项解析器]
  U --> J

  R0 -->|纯图片| I1[PaddleOCR 整图或分块]
  I1 --> J

  subgraph IR["IR 统一契约"]
    J
    K[元数据: doc_id page/section bbox type confidence hash parser_version]
  end

  J --> K

  subgraph OPTIONAL["可选: Qwen-VL @ OpenRouter"]
    L{需图述或 OCR 失败兜底?}
    K --> L
    L -->|是| M[一句话图述 ≤60字]
    L -->|否| N[跳过]
    M --> O[写入块 payload: vlm_caption + model_id]
    N --> O
  end

  subgraph RAG["RAG 入库"]
    O --> P[按 §4.2.3a：章节感知 + IR 再切分]
    P --> Q[bge-m3 本地 dense+sparse → Qdrant]
    P --> R[Qdrant upsert + payload]
  end
```

#### 4.2.3 中间表示（IR）与入库契约（开发约束）

- **块类型**：`title/paragraph/list/table/figure/equation/noise`（至少覆盖：标题、正文、表格、图表）
- **每块必备字段**（缺一不可，否则禁止入库）：
  - `doc_id`、`page`、`bbox`（统一坐标体系）、`block_type`、`text`
  - `source_hash`（文件hash或页hash）、`parser_version`
  - 扫描件额外：`ocr_confidence`
  - 表格额外：`structured`（headers/rows）
- **可追溯引用**：UI/报告中引用必须能回指到 `doc_id/page/bbox`（满足合规叙事与审计）。
- **章节线索（强烈建议写入 IR，供 §4.2.3a 使用）**：`section_path`（自根至当前的小标题栈，如 `["第二章","用药原则","二甲双胍"]`）或等价 `heading_level` + `heading_text`；解析器若无法恢复则允许为空，但不得在分块阶段伪造。

#### 4.2.3a 向量入库分块策略（章节感知 + IR 再切分，固定）

> **目标**：在保持 **IR 版面语义** 的前提下，控制 **嵌入粒度** 与 **检索可定位性**，减少「固定 512 滑窗」带来的边界割裂与近重复向量；与 **bge-m3** 长度约束及 §4.2.4 表格双表示一致。

**两层结构（不得混淆）**：

| 层级 | 含义 | 是否写入 Qdrant |
|------|------|-----------------|
| **IR 块** | 解析器产出的 `title/paragraph/table/figure/...` | 否（仅溯源）；向量入库的是其**派生子块** |
| **向量块（chunk）** | 面向 embedding 的一段文本 + 元数据 | 是；每条 Qdrant 点对应一个 chunk |

**计量口径**：分块阈值以 **tokenizer 计 token** 为准（与 bge-m3 服务或本地编码器一致），禁止仅用「字符数」拍脑袋；中文指南默认 **目标上限 `chunk_max_tokens`：512～768**（项目内取单一常数并写入配置），**相邻子块 overlap：`overlap_tokens`：64～96**（仅在对**同一 IR 块**二次切分时使用）。

**规则 1 — 章节感知（优于纯滑窗）**：

- 优先在 **`block_type=title`** 或解析器给出的 **标题边界** 处断开；同一 `section_path` 下的连续 `paragraph/list` 可 **合并为一个候选文本**，直至接近 `chunk_max_tokens` 再切。
- 避免把「小标题 + 正文第一条」硬切成两半：合并时保留标题行在 chunk 首部。

**规则 2 — IR 块内再切分（条件触发）**：

- 若某 IR 块拼接后 token 数 **≤ `chunk_max_tokens`**：**直接生成 1 个向量块**，**不再**做无意义二次滑窗（减少冗余向量）。
- 若 **超长**：对该 IR 块做 **递归二分 / 语义切分**（实现任选，但必须确定性、可单测），子块之间施加 `overlap_tokens`；每个子块 payload 带 **`chunk_index` / `parent_ir_block_id`**（见 §4.0.D）。

**规则 3 — 表格 `table`**：

- **主检索单元**：仍以 §4.2.4 的 **「摘要句 + structured 指针」** 为主，生成 **至少 1 个**向量块（文本 = 摘要句 + 可选关键列名枚举）。
- **可选增强（Could）**：对「用药剂量、禁忌、目标值」类长表，允许 **按行或按逻辑块** 衍生额外向量块（同一 `parent_ir_block_id`），文本为「摘要句 + 该行关键字段」；**需控总量**（每表子块上限配置化），避免索引爆炸。

**规则 4 — 图表 `figure`**：

- 向量文本 = **图注**（若有）+ **VLM 短图述**（若有）+ 一句 **来源占位**（`doc_id/page`）；**禁止**仅因图大而无意义切片。

**规则 5 — 检索侧扩展（与 Modular RAG 对齐）**：

- **召回**：仍用小粒度向量块（当前策略产物）。
- **送入 LLM 前**：若命中块的 payload 含 `parent_ir_block_id`，**允许**在 `compress` 阶段 **拼接同 IR 相邻子块或回退到表格 structured**（实现为 §4.2.6 的 Contextual Compression 策略之一），避免上下文过碎。

**规则 6 — 去重（建议）**：

- 同一 `doc_id` 下，对 **规范化后文本** 做 hash；**近重复 chunk 不重复 upsert**（或以 `source_chunk_hash` 覆盖写），降低 Qdrant 体积与干扰命中。

#### 4.2.4 多模态解析约束（确保“稳”而不膨胀）

- **数字PDF优先不OCR**：仅当“可复制文本密度低/解析失败”才走OCR分支。
- **表格必须双表示**：`structured` + “摘要句”并存；摘要句进入向量检索，结构化用于展示与二次推理。
- **图表至少保留图注**：图注缺失时才触发一句话图述；图述必须短、可控、可审计。
- **医疗文本规范化**：统一单位与常见缩写（mmHg、mmol/L、HbA1c等）；保留原始文本以便审计。
- **增量与缓存**：同一 `source_hash` 不重复解析；页级缓存支持断点续跑与调参对比。

#### 4.2.5 与检索/重排的对齐（RAG质量约束）

- **Payload过滤字段**：至少包含 `doc_id/page/block_type/source/ocr_confidence`（可扩展：`disease/section/table_name`、`section_path`、`parent_ir_block_id`）。
- **块级权重建议**：Rerank阶段可对 `table/figure` 与 `title` 提升权重（用于“指标阈值/表格项”召回）；若 `is_table_row_slice=true` 可对「药名/剂量」类查询加权（可选）。
- **长表压缩策略**：入库时生成“指标摘要句 + 原表引用”，检索时优先摘要句进入上下文，必要时再展开结构化表。
- **上下文拼装**：同一 `parent_ir_block_id` 的多子块同时进入 Top-K 时，**Rerank 后可合并为一条上下文单元** 再交给 Compression，降低碎片噪声。

#### 4.2.6 RAG架构范式与模块强制约束（Advanced / Modular RAG）

- **RAG 架构范式**：`LangChain + 单机版 Qdrant`
  - 知识源：加载**慢性病指南 PDF** + **公开 MIMIC 简化数据集**（用于病例叙述/检验指标/用药片段的检索样例）。
  - 存储形态：Qdrant payload 必须保留 `doc_id/page/bbox/source_hash/parser_version` 以支持引用溯源。
- **强制采用 Advanced / Modular RAG**：检索链路必须显式包含以下模块（缺一不可）：
  - **Query Rewrite**：查询改写（口语→检索友好；补全疾病/指标同义词；必要时拆分子问题）。
  - **Hybrid Search**：**本地 bge-m3 稠密 + 稀疏**，Qdrant 对齐（见 §4.0.D）；并支持 payload 过滤。
  - **Reranker**：重排序（对候选块进行二次排序；表格/标题/图注可加权）。
  - **Contextual Compression**：上下文压缩（长表/长段落压缩为“摘要句 + 引用指针”，减少上下文占用）。
- **工程实现约束（代码可审计）**：
  - 每个模块必须是**独立函数/类**（可单测、可替换、可观测），不得把整条链路写成“单个超长函数”。
  - **必须在代码注释中标注模块归属**（例如：`# Module: Query Rewrite` / `# Module: Hybrid Search` / `# Module: Reranker` / `# Module: Contextual Compression`），以便面试/审计快速定位。

### 5. 合规、安全与伦理设计（Compliance, Security & Ethics）

- **隐私保护**：所有患者数据匿名化，模拟脱敏处理。
- **可解释性**：每步输出强制带RAG来源 + “AI辅助，需人工最终审核”标注。
- **审计**：LangSmith全程Trace + 时间戳日志；**业务侧**关键操作追加写入 **`audit_events` 表**（见 §4.0.E），与 LangSmith 互补（后者偏链路，前者偏合规留痕）。
- **API 与多租户**：演示态鉴权与 `X-Tenant-ID` 约定见 §4.0.F；生产可演进为 OIDC / 医院统一认证。
- **Human-in-the-Loop**：关键节点（风险预警、最终报告）支持中断等待人工确认。
- **风险控制**：不确定时Prompt强制请求补充信息或转人工；Demo明确标注“仅供学习演示，非临床使用”。
- **符合标准**：参考上海市2026卫生健康工作要点、个人信息保护法、NMPA医疗AI相关指导原则。

### 6. 评估与测试计划（Evaluation & Testing）

- **测试集**：10个模拟案例（正常糖尿病随访、高风险异常、边缘依从性差等）。
- **评估指标**：
  - 技术：计划准确率>90%、幻觉率<5%、端到端成功率100%。
  - 业务：随访依从率模拟提升≥25%、医生时间节省模拟≥35%、风险预警及时率100%。
- **方法**：自动Eval脚本 + LangSmith Trace分析 + 人工金标准对比。
- **输出物**：Eval报告（PDF/Excel）+ Trace截图（简历/面试必备）。
- **单元测试（pytest）**：覆盖 Modular RAG 四段（rewrite / hybrid / rerank / compress）、阈值与风险 Tool、Pydantic Schema、纯逻辑节点；LLM 以 **mock / 录制响应** 隔离，保证 CI 快速、可重复。
- **集成测试（pytest + httpx.AsyncClient / TestClient）**：拉起 **FastAPI + SqliteSaver（或内存 saver）+ stub LLM**，跑通「建会话 → 多轮 `/message` → `/human_review` 四种 `action`」主路径及 401/403 鉴权负例，与 §4.0.F 对齐。

### 7. 开发路线图与时间估算（Roadmap）

- **Week 1**：环境搭建 + LangGraph骨架 + Intake/Planner节点实现 + RAG知识库。
- **Week 2**：Executor/Risk/Reporter节点 + Human-in-the-Loop + LangSmith集成 + Streamlit Demo。
- **Week 3**：测试、Eval报告、GitHub包装 + Demo视频录制。
- **总时长**：2-3周（适合4月底入职准备）。

### 8. 风险与缓解措施（Risks & Mitigations）

- **幻觉风险** → RAG强制 + Few-shot + 来源引用。
- **合规风险** → 所有输出标注 + Demo disclaimer。
- **性能风险** → **OpenRouter 调用 DeepSeek**（可切换同网关上的更快/更小模型）+ **降低 max_tokens / 合理 timeout**；RAG 侧 **compress + top_k 限制**；Demo 不要求本地 GPU。
- **扩展风险** → 模块化设计，便于后续适配金融贷款审批项目。

**本方案设计严格遵循企业级AI Agent工程规范**（需求驱动、状态机显式编排、合规审计、可观测性、量化评估），与之前《需求报告》完全对应，可直接作为GitHub README技术部分，并支撑简历亮点描述：“基于LangGraph状态机构建医疗慢性病随访多智能体闭环系统，集成RAG、Human-in-the-Loop与LangSmith可观测性，模拟业务指标显著提升，匹配上海医学AI指挥舱场景。”

这份方案设计报告是项目开发的蓝图。下一步我将根据本报告，立即提供**LangGraph完整代码骨架（已适配慢性病随访节点）**、**医疗专用Prompt模板集**和**RAG构建脚本**。

是否现在输出代码实现部分？或者需要我调整方案的某个模块（例如增加多模态支持或特定慢性病类型如糖尿病/高血压）？请告诉我，我们继续推进！