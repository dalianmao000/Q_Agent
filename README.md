# Semiconductor Quality Analysis AI Agent System

基于 Claude Code (Skills + Agents + MCP + Plugins) 架构的半导体质量分析系统。

## 项目结构

- `skills/` - 领域技能封装
- `agents/` - 多智能体协作
- `mcp/` - 外部系统接入
- `plugins/` - 算法插件
- `core/` - 核心共享模块

## 快速开始

```bash
# 安装依赖
pip install -e .

# 启动 MCP Servers
docker-compose up -d mcp-mes mcp-spc

# 运行测试
pytest tests/
```

## Phase 1 MVP 功能

- [ ] MCP MES Server (Lot/Wafer 数据接入)
- [ ] MCP SPC Server (SPC 控制图数据)
- [ ] DetectAgent (异常检测)
- [ ] RiskAgent (风险排序)