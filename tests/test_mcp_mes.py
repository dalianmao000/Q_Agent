"""Tests for MCP MES Server."""

import pytest
from mcp.mes_server import MESMcpServer, LotInfo, WaferInfo


@pytest.fixture
def server():
    return MESMcpServer()


def test_get_lot_info(server):
    """Test getting lot information."""
    lot_info = server.get_lot_info("LOT001")
    assert lot_info is not None
    assert lot_info.lot_id == "LOT001"
    assert lot_info.product_id.startswith("PROD-")


def test_get_lot_history(server):
    """Test getting lot process history."""
    history = server.get_lot_history("LOT001")
    assert isinstance(history, list)
    assert len(history) >= 0


def test_get_wafer_list(server):
    """Test getting wafer list for a lot."""
    wafers = server.get_wafer_list("LOT001")
    assert isinstance(wafers, list)
    assert len(wafers) == 25
    assert wafers[0].lot_id == "LOT001"


def test_get_wafer_details(server):
    """Test getting wafer details."""
    wafer = server.get_wafer_details("LOT001-W05")
    assert wafer is not None
    assert wafer.wafer_id == "LOT001-W05"
    assert wafer.slot_number == 5


def test_get_lot_parameters(server):
    """Test getting lot process parameters."""
    params = server.get_lot_parameters("LOT001")
    assert isinstance(params, list)
    assert len(params) > 0
    assert params[0].name in ["temperature_2200", "pressure_150", "time_duration"]


def test_invalid_wafer_id(server):
    """Test handling of invalid wafer ID format."""
    wafer = server.get_wafer_details("INVALID")
    assert wafer is None