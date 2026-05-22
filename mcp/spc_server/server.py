"""MCP SPC Server implementation."""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import httpx
from core.config import settings


@dataclass
class ControlChartPoint:
    """Single point in a control chart."""
    timestamp: datetime
    value: float
    lcl: float  # Lower Control Limit
    ucl: float  # Upper Control Limit
    cl: float   # Center Line
    is_violation: bool = False


@dataclass
class SPCAlert:
    """SPC alert from monitoring."""
    alert_id: str
    test_item: str
    alert_type: str
    severity: str
    message: str
    timestamp: datetime
    lot_id: Optional[str] = None
    wafer_id: Optional[str] = None


class SPCMcpServer:
    """MCP Server for SPC data access."""

    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or settings.spc_server_url
        self.client = httpx.Client(timeout=30.0)

    def get_control_chart_data(
        self,
        test_item: str,
        start_time: datetime,
        end_time: datetime,
        equipment_id: Optional[str] = None
    ) -> List[ControlChartPoint]:
        """Get control chart data for a specific test item."""
        import random
        random.seed(42)

        points = []
        current_time = start_time
        center_value = 2200.0
        ucl = center_value + 50
        lcl = center_value - 50

        while current_time < end_time:
            value = center_value + random.gauss(0, 10)
            is_violation = random.random() < 0.05
            if is_violation:
                value = center_value + random.choice([-80, 80])

            points.append(ControlChartPoint(
                timestamp=current_time,
                value=value,
                lcl=lcl,
                ucl=ucl,
                cl=center_value,
                is_violation=is_violation
            ))

            current_time += timedelta(minutes=5)

        return points

    def get_spc_alerts(
        self,
        product_line: str,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> List[SPCAlert]:
        """Get SPC alerts for a product line."""
        now = datetime.now()
        if start_time is None:
            start_time = now - timedelta(hours=24)
        if end_time is None:
            end_time = now

        alerts = [
            SPCAlert(
                alert_id="ALT001",
                test_item="temperature_2200",
                alert_type="RULE_VIOLATION",
                severity="HIGH",
                message="Value exceeded UCL at 2026-05-22T10:30:00Z",
                timestamp=datetime(2026, 5, 22, 10, 30),
                lot_id="LOT001",
                wafer_id=None
            ),
            SPCAlert(
                alert_id="ALT002",
                test_item="pressure_150",
                alert_type="TREND",
                severity="MEDIUM",
                message="6 consecutive points trending upward",
                timestamp=datetime(2026, 5, 22, 9, 0),
                lot_id="LOT001",
                wafer_id=None
            ),
            SPCAlert(
                alert_id="ALT003",
                test_item="thickness_4000",
                alert_type="SHIFT",
                severity="HIGH",
                message="Mean shifted by 2.5 sigma",
                timestamp=datetime(2026, 5, 22, 8, 0),
                lot_id="LOT002",
                wafer_id=None
            )
        ]

        return [
            a for a in alerts
            if start_time <= a.timestamp <= end_time
        ]

    def subscribe_alerts(
        self,
        product_line: str,
        callback=None
    ):
        """Subscribe to real-time SPC alerts."""
        return iter([])

    def check_control_rules(
        self,
        test_item: str,
        values: List[float]
    ) -> Dict[str, Any]:
        """Check SPC control rules (Western Electric rules)."""
        violations = []

        if len(values) < 20:
            return {"valid": False, "violations": [], "message": "Insufficient data"}

        mean = sum(values) / len(values)
        std = (sum((x - mean) ** 2 for x in values) / len(values)) ** 0.5
        ucl = mean + 3 * std
        lcl = mean - 3 * std

        for i, v in enumerate(values):
            if v > ucl or v < lcl:
                violations.append({
                    "rule": "SINGLE_POINT_OUTSIDE",
                    "position": i,
                    "value": v,
                    "limit": "UCL" if v > ucl else "LCL"
                })

        for i in range(len(values) - 2):
            window = values[i:i+3]
            w_mean = sum(window) / 3
            above_2sigma = sum(1 for v in window if abs(v - mean) > 2 * std)
            if above_2sigma >= 2:
                violations.append({
                    "rule": "TWO_OF_THREE_BEYOND_2SIGMA",
                    "position": i,
                    "values": window
                })

        return {
            "valid": True,
            "test_item": test_item,
            "violations": violations,
            "total_points": len(values),
            "mean": mean,
            "std": std
        }

    def close(self):
        """Close HTTP client."""
        self.client.close()


def create_server() -> SPCMcpServer:
    """Create SPC MCP server instance."""
    return SPCMcpServer()