"""Risk assessment type definitions."""

from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class Priority(str, Enum):
    """Risk priority levels."""
    P0 = "P0"  # Critical - immediate action
    P1 = "P1"  # High - 24h action
    P2 = "P2"  # Medium - 1 week action
    P3 = "P3"  # Low - monitor


class Recommendation(str, Enum):
    """Action recommendations."""
    REVIEW = "review"
    HOLD = "hold"
    TEST_MORE = "test_more"
    RELEASE = "release"


class RiskAssessment(BaseModel):
    """Risk assessment result for a Lot/Wafer."""
    lot_id: str = Field(..., description="Lot identifier")
    wafer_id: Optional[str] = Field(None, description="Wafer identifier")
    risk_score: float = Field(..., ge=0.0, le=100.0, description="Overall risk score 0-100")
    priority: Priority = Field(..., description="Priority level")
    contributing_anomalies: List[str] = Field(default_factory=list)
    recommendation: Recommendation = Field(..., description="Recommended action")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in risk assessment")
    timestamp: datetime = Field(default_factory=datetime.now)

    def __str__(self) -> str:
        return f"RiskAssessment({self.lot_id}, score={self.risk_score}, priority={self.priority.value})"