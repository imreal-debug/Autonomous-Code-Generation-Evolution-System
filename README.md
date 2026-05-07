# ACGES - 全栈代码自主生成与演进系统

> **Autonomous Code Generation & Evolution System**
>
> 输入一条自然语言需求，输出一套可运行的全栈代码。9 个 AI Agent 协同工作，覆盖从需求分析到交付报告的完整软件开发生命周期。

---

## 项目简介

ACGES 是一款基于多 Agent 协同的全栈代码自主生成平台。传统软件开发中，从需求到可运行代码需要经历需求评审、架构设计、前后端编码、联调测试等多个环节，涉及产品经理、架构师、前端工程师、后端工程师、测试工程师等多个角色，周期以周为单位。

**ACGES 将这一过程压缩至分钟级别**，实现"一条需求进、完整代码出"的端到端自动化闭环。系统内部由 9 个专业化 AI Agent 自动协同，无需人工干预即可完成需求拆解、领域建模、API 设计、前后端代码生成、自动化测试与交付报告的全流程。

---

## 核心亮点

### 1. 多 Agent 协同架构

系统构建了 9 个专业化 Agent，每个 Agent 职责明确、独立运作，通过 LangGraph 工作流引擎实现智能调度：

| Agent | 职责 | 产出物 |
|-------|------|--------|
| 需求解析 Agent | 自然语言 → 结构化任务图 | JSON 任务依赖 DAG |
| 领域建模 Agent | 实体识别与数据建模 | SQLAlchemy Model + Pydantic Schema |
| 契约生成 Agent | API 接口设计 | OpenAPI 3.0 规范 |
| 后端代码生成 Agent | FastAPI 全栈代码 | 路由 + 服务层 + 数据库层 |
| 前端代码生成 Agent | React 页面与组件 | 页面 + 组件 + API 封装 |
| 配置生成 Agent | 容器化部署配置 | Dockerfile + docker-compose |
| QA Agent | 自动化测试执行 | 结构化测试报告 |
| 反思修复 Agent | 失败分析与自动修复 | 修复指令 + 重试调度 |
| 交付报告 Agent | 全链路汇总 | Markdown 交付文档 |

### 2. 并行执行与条件路由

- **并行生成**：后端与前端代码生成节点并行运行，互不阻塞，效率提升 40%+
- **条件路由**：测试通过 → 直接生成报告；测试失败 → 反思修复 → 重新生成
- **重试熔断**：最大重试次数可控（默认 3 次），达到上限强制输出报告，避免死循环

### 3. 自动化测试与反思修复闭环

系统内置 QA Agent 自动执行 pytest（后端）和 vitest（前端）测试。当测试失败时，反思修复 Agent 会分析错误日志、定位根因、生成精确修复指令，并触发代码重新生成。这一闭环机制确保生成代码的可靠性，无需人工调试介入。

### 4. 实时可视化进度追踪

基于 React + Ant Design 构建的交互式控制台，提供：

- **Agent 执行时间线**：实时展示每个 Agent 的运行状态与耗时
- **代码预览面板**：语法高亮查看生成的前后端代码
- **测试结果仪表盘**：通过率、失败详情一目了然
- **交付报告查看器**：可下载的完整 Markdown 文档
- **SSE 实时推送**：毫秒级进度同步，全程透明可见

### 5. 双 LLM 通道支持

支持 OpenAI GPT-4o 与 Anthropic Claude 双通道调用，具备自动降级能力。当主通道异常时自动切换备用通道，保障任务连续性。

### 6. 工程化质量保障

- **代码校验**：Python AST 解析 + Ruff 静态检查，确保生成代码语法正确
- **类型安全**：前端 TypeScript 严格模式，后端 Pydantic 数据校验
- **异步架构**：FastAPI 异步接口 + SQLAlchemy AsyncSession，高并发友好
- **容器化部署**：一键 docker-compose 启动，零配置上手

---

## 技术架构

```
┌─────────────────────────────────────────────────────────┐
│                    演示控制台 (React + Ant Design)         │
│   需求输入 │ Agent 时间线 │ 代码预览 │ 测试结果 │ 交付报告   │
└────────────────────────┬────────────────────────────────┘
                         │ REST API + SSE
┌────────────────────────┴────────────────────────────────┐
│                  编排引擎 (FastAPI + LangGraph)            │
│                                                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ 需求解析  │→│ 领域建模  │→│ 契约生成  │→│ 代码生成  │ │
│  │  Agent   │  │  Agent   │  │  Agent   │  │  Agent   │ │
│  └──────────┘  └──────────┘  └──────────┘  └────┬─────┘ │
│                                                  │       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐       │       │
│  │ 交付报告  │←│ QA Agent  │←│ 配置生成  │←──────┘       │
│  │  Agent   │  │          │  │  Agent   │               │
│  └──────────┘  └────┬─────┘  └──────────┘               │
│                     │ 失败                               │
│                     ▼                                    │
│              ┌──────────┐                                │
│              │ 反思修复  │ → 重新生成 → 回到 QA            │
│              │  Agent   │   （最多 3 次）                  │
│              └──────────┘                                │
└─────────────────────────────────────────────────────────┘
```

---

## 技术栈

| 层级 | 技术选型 | 说明 |
|------|----------|------|
| Agent 编排 | LangGraph | 有向无环图状态机，原生支持并行与条件路由 |
| 后端框架 | FastAPI | 异步、高性能、自动 OpenAPI 文档 |
| ORM | SQLAlchemy 2.0 + Alembic | 现代化 Python ORM + 数据库迁移 |
| 前端框架 | React 18 + TypeScript 5 | 组件化、类型安全 |
| UI 组件库 | Ant Design 5 | 企业级 UI，开箱即用 |
| 构建工具 | Vite 6 | 极速 HMR |
| LLM 接口 | OpenAI / Anthropic | 双通道，支持 fallback |
| 测试框架 | pytest + vitest | 前后端自动化测试 |
| 代码质量 | Ruff + ESLint | 静态检查与格式化 |

---

## 项目结构

```
acges/
├── orchestrator/                  # Agent 编排层 (Python)
│   ├── main.py                    # LangGraph 图定义 + FastAPI 入口
│   ├── config.py                  # 配置管理（API Key、模型选择）
│   ├── state.py                   # 状态 Schema 定义
│   ├── agents/                    # 9 个 Agent 实现
│   │   ├── requirement_parser.py  # 需求解析
│   │   ├── domain_modeler.py      # 领域建模
│   │   ├── contract_generator.py  # 契约生成
│   │   ├── backend_generator.py   # 后端代码生成
│   │   ├── frontend_generator.py  # 前端代码生成
│   │   ├── config_generator.py    # 配置生成
│   │   ├── qa_agent.py            # QA 测试
│   │   ├── reflection_agent.py    # 反思修复
│   │   └── report_agent.py        # 交付报告
│   ├── prompts/                   # 9 套 Prompt 模板
│   ├── tools/                     # 工具函数
│   │   ├── file_writer.py         # 文件写入
│   │   ├── shell_executor.py      # 命令执行
│   │   ├── code_validator.py      # 代码校验
│   │   ├── test_runner.py         # 测试执行
│   │   ├── log_parser.py          # 日志解析
│   │   ├── workspace.py           # 工作区管理
│   │   └── llm_caller.py          # LLM 调用封装
│   └── api/
│       └── routes.py              # REST API + SSE 端点
│
├── demo-ui/                       # 演示前端 (React + TypeScript)
│   ├── src/
│   │   ├── components/
│   │   │   ├── RequirementInput.tsx   # 需求输入组件
│   │   │   ├── AgentTimeline.tsx      # Agent 时间线
│   │   │   ├── CodePreview.tsx        # 代码预览
│   │   │   ├── TestResult.tsx         # 测试结果
│   │   │   └── ReportViewer.tsx       # 报告查看器
│   │   ├── pages/
│   │   │   └── Dashboard.tsx          # 主控制台
│   │   └── services/
│   │       └── api.ts                 # API 客户端
│   └── package.json
│
├── workspace/                     # 运行时工作区（自动生成）
├── docker-compose.yml             # Docker 编排
├── Makefile                       # 快捷命令
├── .env.example                   # 环境变量模板
└── README.md
```

---

## 快速开始

### 前置条件

- Python 3.11+
- Node.js 18+
- OpenAI API Key 或 Anthropic API Key

### 1. 安装后端依赖

```bash
cd orchestrator
pip install -r requirements.txt
```

### 2. 安装前端依赖

```bash
cd demo-ui
npm install
```

### 3. 配置环境变量

```bash
# 方式一：OpenAI
export OPENAI_API_KEY=sk-xxx

# 方式二：Anthropic
export ANTHROPIC_API_KEY=sk-ant-xxx
export LLM_PROVIDER=anthropic
export LLM_MODEL=claude-sonnet-4-20250514
```

### 4. 启动后端服务

```bash
cd orchestrator
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. 启动前端服务

```bash
cd demo-ui
npm run dev
```

### 6. 访问演示页面

打开浏览器访问 **http://localhost:3000**

### Docker 一键部署（可选）

```bash
# 复制环境变量
cp .env.example .env
# 编辑 .env 填入 API Key

# 启动所有服务
docker-compose up --build
```

---

## 使用示例

在演示页面输入以下需求：

```
请帮我创建一个任务管理系统，要求如下：
1. 用户可以注册和登录（JWT 认证）
2. 支持创建、编辑、删除、查看任务
3. 每个任务包含：标题、描述、状态（待办/进行中/已完成）、优先级（低/中/高）、截止日期
4. 支持按状态和优先级筛选任务
5. 支持为任务添加标签（多对多关系）
6. 提供任务统计仪表盘（按状态分布饼图、按优先级柱状图）
7. 前端使用 React + Ant Design，后端使用 FastAPI + SQLAlchemy
```

系统将自动执行以下流程：

1. **需求解析** → 输出任务依赖图与领域术语表
2. **领域建模** → 生成实体定义、DTO、枚举
3. **契约生成** → 输出 OpenAPI 3.0 规范
4. **代码生成** → 并行生成后端与前端代码
5. **配置生成** → 输出 Docker 与部署配置
6. **测试执行** → 自动运行 pytest + vitest
7. **交付报告** → 输出完整交付文档

---

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/tasks | 提交新任务 |
| GET | /api/tasks/{task_id} | 查询任务状态 |
| GET | /api/tasks/{task_id}/files | 获取已生成文件列表 |
| GET | /api/tasks/{task_id}/file?path=xxx | 获取指定文件内容 |
| GET | /api/tasks/{task_id}/report | 获取交付报告 |
| GET | /api/tasks/{task_id}/stream | SSE 实时进度推送 |
| DELETE | /api/tasks/{task_id} | 取消任务 |

---

## 核心指标

| 指标 | 数据 |
|------|------|
| 代码文件数 | 56 个 |
| Agent 数量 | 9 个 |
| Prompt 模板 | 9 套 |
| API 端点 | 7 个 |
| 前端组件 | 5 个 |
| 工具模块 | 6 个 |
| 支持的 LLM | OpenAI GPT-4o / Anthropic Claude |

---

## 未来规划

| 方向 | 说明 |
|------|------|
| 增量代码更新 | 支持在已有项目基础上添加新功能 |
| 多 LLM 动态路由 | 根据任务类型自动选择最优模型 |
| 语义记忆系统 | 利用历史项目经验提升生成质量 |
| 可视化 DAG 编辑器 | 允许用户手动调整任务依赖关系 |
| 多语言支持 | 扩展到 Java/Spring Boot、Go/Gin 等后端框架 |
| 人类反馈回路 | 在关键节点插入人工审批步骤 |
| 对话式迭代 | 支持用户对生成结果进行自然语言反馈 |

---

## 许可证

MIT License
