"""MCP MES Server implementation."""

from typing import Optional, List
from dataclasses import dataclass
from datetime import datetime
import httpx
from core.config import settings


@dataclass
class LotInfo:
    """Lot information from MES."""
    lot_id: str
    product_id: str
    lot_status: str
    creation_time: datetime
    current_stage: str
    wafer_count: int


@dataclass
class WaferInfo:
    """Wafer information from MES."""
    wafer_id: str
    lot_id: str
    slot_number: int
    wafer_status: str
    die_count: int
    good_die_count: int


@dataclass
class ParameterInfo:
    """Process parameter information."""
    name: str
    value: float
    unit: str
    timestamp: datetime
    equipment_id: str


class MESMcpServer:
    """MCP Server for MES data access."""

    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or settings.mes_server_url
        self.client = httpx.Client(timeout=30.0)

    def get_lot_info(self, lot_id: str) -> Optional[LotInfo]:
        """Get lot information from MES."""
        return LotInfo(
            lot_id=lot_id,
            product_id=f"PROD-{lot_id[:4]}",
            lot_status="ACTIVE",
            creation_time=datetime.now(),
            current_stage="CVD_ETCH",
            wafer_count=25
        )

    def get_lot_history(self, lot_id: str) -> List[dict]:
        """Get lot process history."""
        return [
            {
                "step": "CVD_01",
                "equipment_id": "EQP001",
                "start_time": "2026-05-22T08:00:00Z",
                "end_time": "2026-05-22T10:00:00Z",
                "status": "COMPLETED"
            },
            {
                "step": "ETCH_01",
                "equipment_id": "EQP002",
                "start_time": "2026-05-22T10:30:00Z",
                "end_time": "2026-05-22T12:30:00Z",
                "status": "COMPLETED"
            }
        ]

    def get_wafer_list(self, lot_id: str) -> List[WaferInfo]:
        """Get list of wafers in a lot."""
        return [
            WaferInfo(
                wafer_id=f"{lot_id}-W{i:02d}",
                lot_id=lot_id,
                slot_number=i,
                wafer_status="COMPLETED",
                die_count=1000,
                good_die_count=980 + (i % 5) * 2
            )
            for i in range(1, 26)
        ]

    def get_wafer_details(self, wafer_id: str) -> Optional[WaferInfo]:
        """Get detailed wafer information."""
        parts = wafer_id.split("-W")
        if len(parts) != 2:
            return None

        lot_id = parts[0]
        slot = int(parts[1])

        return WaferInfo(
            wafer_id=wafer_id,
            lot_id=lot_id,
            slot_number=slot,
            wafer_status="COMPLETED",
            die_count=1000,
            good_die_count=985
        )

    def get_lot_parameters(self, lot_id: str) -> List[ParameterInfo]:
        """Get process parameters for a lot."""
        return [
            ParameterInfo(
                name="temperature_2200",
                value=2200.0,
                unit="C",
                timestamp=datetime.now(),
                equipment_id="EQP001"
            ),
            ParameterInfo(
                name="pressure_150",
                value=150.0,
                unit="mTorr",
                timestamp=datetime.now(),
                equipment_id="EQP001"
            ),
            ParameterInfo(
                name="time_duration",
                value=60.0,
                unit="min",
                timestamp=datetime.now(),
                equipment_id="EQP001"
            )
        ]

    def close(self):
        """Close HTTP client."""
        self.client.close()


def create_server() -> MESMcpServer:
    """Create MES MCP server instance."""
    return MESMcpServer()