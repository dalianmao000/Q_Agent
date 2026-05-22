# Semiconductor Quality Analysis AI Agent System

基于 Claude Code (Skills + Agents + MCP + Plugins) 架构的半导体质量分析系统。

## 项目概述

面向半导体制造质量分析的 AI Agent 系统，实现：
- 多源数据（MES/SPC）接入
- 异常检测（单变量/组合/趋势/隐性高风险）
- Lot/Wafer 风险排序与优先级判定
- 人机协同决策支持

## 技术栈

| 层级 | 技术 |
|------|------|
| Agent 框架 | Claude Code Agents + LangGraph |
| Skills | Claude Code Skills (领域知识封装) |
| MCP | FastMCP (外部系统接入) |
| 异常检测 | PyOD (孤立森林/LOF/PCA) |
| 配置管理 | pydantic-settings |
| 测试 | pytest (71 tests) |

## 项目结构

```
semiconductor-quality-agent/
├── CLAUDE.md                    # Claude Code 项目配置
├── README.md                    # 项目文档
├── pyproject.toml               # Python 依赖配置
├── docker-compose.yml           # 开发环境
│
├── skills/                      # Skills Layer
│   └── semiconductor-quality-spc/
│       ├── SPEC.md              # Skill 定义
│       ├── prompts/             # Prompt 模板
│       │   ├── anomaly_detection.md
│       │   ├── risk_ranking.md
│       │   └── explanation.md
│       └── knowledge/            # 知识库
│           └── failure_modes.json
│
├── agents/                      # Agents Layer
│   ├── orchestrator/            # 工作流编排
│   ├── data_agent/              # 数据准备
│   ├── detect_agent/            # 异常检测
│   └── risk_agent/              # 风险评估
│
├── mcp/                          # MCP Layer
│   ├── mes_server/              # MES 数据接入
│   └── spc_server/              # SPC 数据接入
│
├── plugins/                      # Plugins Layer
│   └── pyod_plugin/             # PyOD 异常检测
│
├── core/                        # Core Layer
│   ├── types/                   # 类型定义
│   └── config/                  # 配置管理
│
└── tests/                       # 测试 (12 files, 71 tests)
```

## Phase 1 MVP 功能 (已实现)

- [x] MCP MES Server (Lot/Wafer 数据接入)
- [x] MCP SPC Server (SPC 控制图数据)
- [x] DetectAgent (异常检测引擎)
- [x] RiskAgent (风险排序引擎)
- [x] Orchestrator (工作流编排)
- [x] DataAgent (数据准备)
- [x] semiconductor-quality-spc Skill

## 快速开始

### 环境要求

- Python 3.11+
- Docker (for MCP Servers)

### 安装

```bash
# 克隆项目
cd semiconductor-quality-agent

# 安装 Python 依赖
pip install -e .

# 安装 PyOD (异常检测库)
pip install pyod
```

### 运行测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试
pytest tests/test_detect_agent.py -v
```

### 启动 MCP Servers

```bash
# 使用 Docker Compose 启动
docker-compose up -d mcp-mes mcp-spc

# 或手动启动 (需要分别启动 mes_server 和 spc_server)
```

## 核心组件

### Agents

| Agent | 职责 | 状态 |
|-------|------|------|
| Orchestrator | 工作流编排、状态机管理 | ✅ |
| DataAgent | 数据获取、清洗、特征工程 | ✅ |
| DetectAgent | 多方法异常检测协调 | ✅ |
| RiskAgent | TOPSIS 风险评分、优先级判定 | ✅ |

### MCP Servers

| Server | 数据类型 | 状态 |
|--------|---------|------|
| MES Server | Lot/Wafer/参数数据 | ✅ |
| SPC Server | 控制图/告警数据 | ✅ |

### Plugins

| Plugin | 功能 | 状态 |
|--------|------|------|
| PyOD Plugin | 单变量/多变量/趋势异常检测 | ✅ |

## API 使用示例

### DetectAgent

```python
from agents.detect_agent import DetectAgent
from core.types.message import AgentMessage, MessageType, AgentContext

agent = DetectAgent()
message = AgentMessage(
    sender="test",
    receiver="DetectAgent",
    type=MessageType.TASK_REQUEST,
    payload={
        "features": {"temp_2200": [100, 200, 300], "pressure_150": [50, 60, 70]},
        "lot_id": "LOT001"
    },
    context=AgentContext(trace_id="test-trace", step=1)
)

result = await agent.process(message)
print(result.payload["anomalies"])
```

### RiskAgent

```python
from agents.risk_agent import RiskAgent

agent = RiskAgent()
assessment = agent.assess_risk(
    lot_id="LOT001",
    wafer_id="WAFER001",
    anomalies=[...]
)
print(f"Risk Score: {assessment.risk_score}, Priority: {assessment.priority}")
```

### MCP Server

```python
from mcp.mes_server import MESMcpServer

server = MESMcpServer()
lot_info = server.get_lot_info("LOT001")
wafer_list = server.get_wafer_list("LOT001")
parameters = server.get_lot_parameters("LOT001")
```

## 开发指南

### 添加新 Agent

1. 在 `agents/` 下创建新目录
2. 实现 `Agent` 类，实现 `process(message)` 方法
3. 在 `core/types/message.py` 中定义消息格式
4. 编写测试

### 添加新 MCP Server

1. 在 `mcp/` 下创建新目录
2. 实现 MCP Server 类
3. 在 `tools.yaml` 中定义工具接口
4. 编写测试

### 添加新检测方法

1. 在 `plugins/pyod_plugin/detect.py` 中添加方法
2. 实现 `detect_*` 方法
3. 编写单元测试

## 测试覆盖

| 模块 | 测试数 | 状态 |
|------|--------|------|
| Core Types | 23 | ✅ |
| Configuration | 5 | ✅ |
| PyOD Plugin | 5 | ✅ |
| DetectAgent | 4 | ✅ |
| RiskAgent | 6 | ✅ |
| DataAgent | 6 | ✅ |
| Orchestrator | 10 | ✅ |
| MCP MES | 6 | ✅ |
| MCP SPC | 6 | ✅ |
| **Total** | **71** | **✅** |

## 下一步计划

- [ ] Phase 2: 空间分析 (Wafer Map)
- [ ] Phase 3: 相似案例检索 (RAG)
- [ ] Phase 4: 规则引擎与人机闭环

## 许可证

MIT