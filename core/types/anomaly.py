"""Anomaly type definitions."""

from datetime import datetime
from enum import Enum
from typing import ClassVar, Dict, List, Optional
from pydantic import BaseModel, Field


class AnomalyType(str, Enum):
    """Anomaly detection types."""
    UNIVARIATE = "univariate"
    MULTIVARIATE = "multivariate"
    TREND = "trend"
    LATENT = "latent"


class Anomaly(BaseModel):
    """Single anomaly detected."""
    id: str = Field(..., description="Unique anomaly identifier")
    type: AnomalyType = Field(..., description="Anomaly type")
    features: List[str] = Field(..., description="Contributing feature names")
    scores: Dict[str, float] = Field(..., description="Feature importance scores")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence")
    timestamp: datetime = Field(default_factory=datetime.now)

    def __str__(self) -> str:
        return f"Anomaly({self.type.value}, conf={self.confidence:.2f}, features={self.features})"


class AnomalyList(BaseModel):
    """List of anomalies for a single analysis."""
    HIGH_CONFIDENCE_THRESHOLD: ClassVar[float] = 0.7

    anomalies: List[Anomaly] = Field(default_factory=list)
    total_count: int = 0
    high_confidence_count: int = 0

    def add(self, anomaly: Anomaly) -> None:
        self.anomalies.append(anomaly)
        self.total_count += 1
        if anomaly.confidence >= self.HIGH_CONFIDENCE_THRESHOLD:
            self.high_confidence_count += 1

    def get_by_type(self, anomaly_type: AnomalyType) -> List[Anomaly]:
        return [a for a in self.anomalies if a.type == anomaly_type]