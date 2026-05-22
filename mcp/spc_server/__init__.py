"""MCP SPC Server - Statistical Process Control integration."""

__version__ = "0.1.0"

from mcp.spc_server.server import SPCMcpServer, ControlChartPoint, SPCAlert

__all__ = ["SPCMcpServer", "ControlChartPoint", "SPCAlert"]