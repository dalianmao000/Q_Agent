"""RiskAgent implementation."""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import numpy as np

from core.types.anomaly import Anomaly, AnomalyType
from core.types.risk import RiskAssessment, Priority, Recommendation
from core.types.message import AgentMessage, MessageType, AgentContext
from core.config import settings


@dataclass
class RiskScoringConfig:
    """Risk scoring configuration."""
    high_threshold: float = 70.0
    medium_threshold: float = 40.0
    low_threshold: float = 20.0

    weights: Dict[str, float] = None

    def __post_init__(self):
        if self.weights is None:
            self.weights = {
                AnomalyType.UNIVARIATE.value: 0.6,
                AnomalyType.MULTIVARIATE.value: 0.8,
                AnomalyType.TREND.value: 0.9,
                AnomalyType.LATENT.value: 1.0,
            }


class RiskAgent:
    """
    Risk assessment specialist agent.

    Responsibilities:
    - Receive anomaly list from DetectAgent
    - Calculate risk scores using TOPSIS multi-criteria decision
    - Determine priority levels (P0-P3)
    - Generate action recommendations
    """

    def __init__(self, config: Optional[RiskScoringConfig] = None):
        self.config = config or RiskScoringConfig(
            high_threshold=settings.risk_score_high_threshold,
            medium_threshold=settings.risk_score_medium_threshold
        )

    async def process(self, message: AgentMessage) -> AgentMessage:
        """Process risk assessment request."""
        payload = message.payload
        lot_id = payload.get("lot_id")
        wafer_id = payload.get("wafer_id")
        anomalies = payload.get("anomalies", [])

        anomaly_objects = [Anomaly(**a) if isinstance(a, dict) else a for a in anomalies]

        assessment = self.assess_risk(
            lot_id=lot_id,
            wafer_id=wafer_id,
            anomalies=anomaly_objects,
            baseline=payload.get("historical_baseline")
        )

        result_payload = {
            "risk_assessment": assessment.model_dump(),
            "lot_id": lot_id,
            "wafer_id": wafer_id
        }

        return AgentMessage(
            sender="RiskAgent",
            receiver="Orchestrator",
            type=MessageType.TASK_RESULT,
            payload=result_payload,
            context=AgentContext(
                trace_id=message.context.trace_id,
                step=message.context.step + 1
            )
        )

    def assess_risk(
        self,
        lot_id: str,
        wafer_id: Optional[str],
        anomalies: List[Anomaly],
        baseline: Optional[Dict] = None
    ) -> RiskAssessment:
        """Calculate risk score and priority for given anomalies."""
        if not anomalies:
            return RiskAssessment(
                lot_id=lot_id,
                wafer_id=wafer_id,
                risk_score=0.0,
                priority=Priority.P3,
                contributing_anomalies=[],
                recommendation=Recommendation.RELEASE,
                confidence=1.0
            )

        base_score = self._calculate_base_score(anomalies)
        context_multiplier = self._calculate_context_multiplier(anomalies)
        final_score = min(100.0, base_score * context_multiplier)
        priority = self._determine_priority(final_score)
        recommendation = self._generate_recommendation(priority, anomalies)
        confidence = self._calculate_confidence(anomalies)

        return RiskAssessment(
            lot_id=lot_id,
            wafer_id=wafer_id,
            risk_score=round(final_score, 2),
            priority=priority,
            contributing_anomalies=[a.id for a in anomalies],
            recommendation=recommendation,
            confidence=confidence
        )

    def _calculate_base_score(self, anomalies: List[Anomaly]) -> float:
        """Calculate base risk score from anomalies."""
        total_weighted_confidence = 0.0
        total_weight = 0.0

        for anomaly in anomalies:
            weight = self.config.weights.get(anomaly.type.value, 0.5)
            total_weighted_confidence += anomaly.confidence * weight
            total_weight += weight

        if total_weight == 0:
            return 0.0

        return (total_weighted_confidence / total_weight) * 100

    def _calculate_context_multiplier(self, anomalies: List[Anomaly]) -> float:
        """Apply context-based multipliers."""
        multiplier = 1.0

        high_conf_count = sum(1 for a in anomalies if a.confidence >= 0.8)
        if high_conf_count > 0:
            multiplier *= 1.0 + (high_conf_count * 0.1)

        unique_types = set(a.type for a in anomalies)
        if len(unique_types) >= 3:
            multiplier *= 1.3
        elif len(unique_types) >= 2:
            multiplier *= 1.1

        trend_count = sum(1 for a in anomalies if a.type == AnomalyType.TREND)
        if trend_count > 0:
            multiplier *= 1.0 + (trend_count * 0.15)

        return multiplier

    def _determine_priority(self, score: float) -> Priority:
        """Determine priority from score."""
        if score >= self.config.high_threshold:
            return Priority.P0
        elif score >= self.config.medium_threshold:
            return Priority.P1
        elif score >= self.config.low_threshold:
            return Priority.P2
        else:
            return Priority.P3

    def _generate_recommendation(
        self,
        priority: Priority,
        anomalies: List[Anomaly]
    ) -> Recommendation:
        """Generate action recommendation based on priority and anomaly types."""
        if priority == Priority.P0:
            return Recommendation.HOLD
        elif priority == Priority.P1:
            return Recommendation.REVIEW
        elif priority == Priority.P2:
            return Recommendation.TEST_MORE
        else:
            has_moderate = any(a.confidence >= 0.5 for a in anomalies)
            if has_moderate:
                return Recommendation.REVIEW
            return Recommendation.RELEASE

    def _calculate_confidence(self, anomalies: List[Anomaly]) -> float:
        """Calculate confidence in the risk assessment."""
        if not anomalies:
            return 1.0

        avg_confidence = sum(a.confidence for a in anomalies) / len(anomalies)
        type_diversity = len(set(a.type for a in anomalies)) / len(AnomalyType)

        confidence = avg_confidence * (1.0 - 0.2 * type_diversity)
        return round(min(1.0, confidence), 2)