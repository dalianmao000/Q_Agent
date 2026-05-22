# Semiconductor Quality Agent

## 项目概述
半导体质量分析 AI Agent 系统，基于 Claude Code Skills + Agents + MCP + Plugins 架构。

## 技术栈
- Python 3.11+, PyOD, LangGraph, FastMCP, pydantic

## 目录结构
- `skills/` - 领域技能 (semiconductor-quality-spc)
- `agents/` - 智能体 (Orchestrator, DetectAgent, RiskAgent)
- `mcp/` - MCP Servers (mes_server, spc_server)
- `plugins/` - 插件 (pyod_plugin)
- `core/` - 核心模块 (types, config, utils)

## 关键约定
- Agent 间通过消息协议通信，格式见 core/types/__init__.py
- 状态机定义见 agents/orchestrator/state_machine.py
- MCP Tools 定义见 mcp/*/tools.yaml