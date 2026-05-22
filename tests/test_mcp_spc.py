"""Tests for MCP SPC Server."""

import pytest
from datetime import datetime, timedelta
from mcp.spc_server import SPCMcpServer, ControlChartPoint, SPCAlert


@pytest.fixture
def server():
    return SPCMcpServer()


@pytest.fixture
def time_range():
    now = datetime.now()
    return now - timedelta(hours=1), now


def test_get_control_chart_data(server, time_range):
    """Test getting control chart data."""
    start, end = time_range
    points = server.get_control_chart_data(
        test_item="temperature_2200",
        start_time=start,
        end_time=end
    )

    assert isinstance(points, list)
    assert len(points) > 0
    assert all(isinstance(p, ControlChartPoint) for p in points)
    first_point = points[0]
    assert first_point.ucl > first_point.cl > first_point.lcl


def test_get_spc_alerts(server):
    """Test getting SPC alerts."""
    alerts = server.get_spc_alerts(product_line="LINE001")
    assert isinstance(alerts, list)


def test_get_spc_alerts_with_time_filter(server, time_range):
    """Test getting SPC alerts with time filter."""
    start, end = time_range
    alerts = server.get_spc_alerts(
        product_line="LINE001",
        start_time=start,
        end_time=end
    )
    assert isinstance(alerts, list)


def test_check_control_rules_valid(server):
    """Test control rules check with sufficient data."""
    import random
    random.seed(42)
    values = [2200 + random.gauss(0, 10) for _ in range(25)]

    result = server.check_control_rules("temperature_2200", values)
    assert result["valid"] is True
    assert isinstance(result["violations"], list)


def test_check_control_rules_insufficient_data(server):
    """Test control rules check with insufficient data."""
    values = [2200, 2210, 2190]

    result = server.check_control_rules("temperature_2200", values)
    assert result["valid"] is False
    assert "Insufficient data" in result["message"]


def test_check_control_rules_violation(server):
    """Test control rules check with actual violation."""
    values = [2200] * 20 + [2350]

    result = server.check_control_rules("temperature_2200", values)
    assert result["valid"] is True
    assert len(result["violations"]) > 0