"""DetectAgent implementation."""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import pandas as pd

from core.types.anomaly import Anomaly, AnomalyType, AnomalyList
from core.types.message import AgentMessage, MessageType, AgentContext
from plugins.pyod_plugin import PyODPlugin


@dataclass
class DetectionConfig:
    """Detection configuration."""
    methods: List[str] = field(default_factory=lambda: ["isolation_forest", "pca_mahalanobis"])
    threshold: float = 0.5
    trend_window: int = 100
    trend_threshold: float = 3.0
    min_confidence: float = 0.3


class DetectAgent:
    """
    Anomaly detection specialist agent.

    Responsibilities:
    - Receive cleaned feature data
    - Run multi-method anomaly detection (univariate, multivariate, trend)
    - Aggregate and normalize results
    - Return anomaly list with confidence scores
    """

    def __init__(self, config: Optional[DetectionConfig] = None):
        self.config = config or DetectionConfig()
        self.plugin = PyODPlugin()

    async def process(self, message: AgentMessage) -> AgentMessage:
        """Process detection request."""
        payload = message.payload
        features = payload.get("features")
        lot_id = payload.get("lot_id", "unknown")

        if isinstance(features, dict):
            features = pd.DataFrame(features)

        anomalies = self.detect(
            features=features,
            time_series=payload.get("time_series", False)
        )

        result_payload = {
            "anomalies": [a.model_dump() for a in anomalies.anomalies],
            "total_count": anomalies.total_count,
            "high_confidence_count": anomalies.high_confidence_count,
            "lot_id": lot_id
        }

        return AgentMessage(
            sender="DetectAgent",
            receiver="Orchestrator",
            type=MessageType.TASK_RESULT,
            payload=result_payload,
            context=AgentContext(
                trace_id=message.context.trace_id,
                step=message.context.step + 1
            )
        )

    def detect(
        self,
        features: pd.DataFrame,
        time_series: bool = False
    ) -> AnomalyList:
        """Run anomaly detection using configured methods."""
        result = AnomalyList()

        for col in features.columns:
            univariate_anomalies = self.plugin.detect_univariate(
                features[col],
                method="isolation_forest"
            )
            for a in univariate_anomalies:
                if a.confidence >= self.config.min_confidence:
                    result.add(a)

        if len(features.columns) >= 2:
            multivariate_anomalies = self.plugin.detect_multivariate(
                features,
                method="pca_mahalanobis"
            )
            for a in multivariate_anomalies:
                if a.confidence >= self.config.min_confidence:
                    result.add(a)

        if time_series:
            for col in features.columns:
                trend_anomalies = self.plugin.detect_trend(
                    features[col],
                    window=self.config.trend_window,
                    threshold=self.config.trend_threshold
                )
                for a in trend_anomalies:
                    if a.confidence >= self.config.min_confidence:
                        result.add(a)

        return result

    def get_detection_summary(self, anomalies: AnomalyList) -> Dict[str, Any]:
        """Generate detection summary statistics."""
        return {
            "total": anomalies.total_count,
            "by_type": {
                atype.value: len(anomalies.get_by_type(atype))
                for atype in AnomalyType
            },
            "high_confidence": anomalies.high_confidence_count,
            "avg_confidence": sum(a.confidence for a in anomalies.anomalies) / max(1, anomalies.total_count)
        }