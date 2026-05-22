# Semiconductor Quality Agent

## 项目概述

半导体质量分析 AI Agent 系统，基于 Claude Code Skills + Agents + MCP + Plugins 架构。

Phase 1 MVP 已完成：多源数据接入、异常检测、风险排序、人机协同决策支持。

## 技术栈

| 层级 | 技术 | 组件 |
|------|------|------|
| Agent 框架 | Claude Code Agents + LangGraph | Orchestrator |
| Skills | Claude Code Skills | semiconductor-quality-spc |
| MCP | FastMCP | mes_server, spc_server |
| 异常检测 | PyOD | pyod_plugin |
| 配置 | pydantic-settings | core/config |
| 测试 | pytest | 71 tests |

## 目录结构

```
skills/
  └── semiconductor-quality-spc/     # Skill: SPC 异常检测领域知识

agents/
  ├── orchestrator/                  # 工作流编排 + 状态机
  ├── data_agent/                    # 数据获取 + 清洗 + 特征工程
  ├── detect_agent/                  # 异常检测协调
  └── risk_agent/                    # 风险评分 + 优先级判定

mcp/
  ├── mes_server/                     # MES 数据接入 (Lot/Wafer/参数)
  └── spc_server/                    # SPC 数据接入 (控制图/告警)

plugins/
  └── pyod_plugin/                   # PyOD 异常检测算法

core/
  ├── types/                         # 类型定义 (Anomaly, Risk, Message, Workflow)
  └── config/                        # 配置管理 (Settings)
```

## 关键约定

### Agent 间通信

Agent 通过 `AgentMessage` 进行通信，格式定义在 `core/types/message.py`：

```python
AgentMessage(
    sender="发送者",
    receiver="接收者",
    type=MessageType.TASK_REQUEST | TASK_RESULT | ERROR,
    payload={...},
    context=AgentContext(trace_id, step, timestamp)
)
```

### 状态机

工作流状态机定义在 `agents/orchestrator/state_machine.py`：

```
IDLE → DATA_READY → DETECTING → RISK_SCORING → PENDING_APPROVAL
                                                            ↓
                                              APPROVED ← REJECTED
                                                ↓
                                            COMPLETED
```

### MCP Tools

MCP Server 工具接口定义在 `mcp/*/tools.yaml`。

### 类型定义

核心类型定义在 `core/types/`：

- `anomaly.py` - Anomaly, AnomalyType, AnomalyList
- `risk.py` - RiskAssessment, Priority, Recommendation
- `message.py` - AgentMessage, MessageType, AgentContext
- `workflow.py` - WorkflowState, WorkflowEvent

## 开发指南

### 添加新 Agent

1. 在 `agents/` 下创建目录
2. 实现 `process(message: AgentMessage) -> AgentMessage` 方法
3. 在 `core/types/__init__.py` 中导出
4. 编写测试 (`tests/test_*_agent.py`)

### 添加新 MCP Server

1. 在 `mcp/` 下创建目录
2. 实现 Server 类
3. 在 `tools.yaml` 中定义工具接口
4. 编写测试 (`tests/test_mcp_*.py`)

### 运行测试

```bash
pytest tests/ -v           # 所有测试
pytest tests/test_*.py -v  # 特定文件
```

## 文件位置

| 文件 | 说明 |
|------|------|
| `skills/semiconductor-quality-spc/SPEC.md` | Skill 定义 |
| `skills/semiconductor-quality-spc/prompts/*.md` | Prompt 模板 |
| `skills/semiconductor-quality-spc/knowledge/failure_modes.json` | 失效模式库 |
| `agents/orchestrator/workflow.yaml` | 工作流配置 |
| `core/config/__init__.py` | Settings 类 |