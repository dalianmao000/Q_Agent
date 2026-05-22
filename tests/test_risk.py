"""Tests for risk type definitions."""

import pytest
from datetime import datetime
from core.types.risk import RiskAssessment, Priority, Recommendation


def test_priority_values():
    """Test Priority enum values."""
    assert Priority.P0.value == "P0"
    assert Priority.P1.value == "P1"
    assert Priority.P2.value == "P2"
    assert Priority.P3.value == "P3"


def test_recommendation_values():
    """Test Recommendation enum values."""
    assert Recommendation.REVIEW.value == "review"
    assert Recommendation.HOLD.value == "hold"
    assert Recommendation.TEST_MORE.value == "test_more"
    assert Recommendation.RELEASE.value == "release"


def test_risk_assessment_creation():
    """Test creating a RiskAssessment instance."""
    risk = RiskAssessment(
        lot_id="LOT-001",
        wafer_id="WAFER-01",
        risk_score=75.0,
        priority=Priority.P1,
        contributing_anomalies=["ANOM-001", "ANOM-002"],
        recommendation=Recommendation.HOLD,
        confidence=0.85
    )
    assert risk.lot_id == "LOT-001"
    assert risk.wafer_id == "WAFER-01"
    assert risk.risk_score == 75.0
    assert risk.priority == Priority.P1
    assert len(risk.contributing_anomalies) == 2
    assert risk.recommendation == Recommendation.HOLD
    assert risk.confidence == 0.85


def test_risk_assessment_str():
    """Test RiskAssessment string representation."""
    risk = RiskAssessment(
        lot_id="LOT-001",
        risk_score=50.0,
        priority=Priority.P2,
        recommendation=Recommendation.REVIEW,
        confidence=0.6
    )
    str_repr = str(risk)
    assert "LOT-001" in str_repr
    assert "score=50.0" in str_repr


def test_risk_assessment_optional_wafer():
    """Test RiskAssessment with optional wafer_id."""
    risk = RiskAssessment(
        lot_id="LOT-002",
        risk_score=30.0,
        priority=Priority.P3,
        recommendation=Recommendation.RELEASE,
        confidence=0.9
    )
    assert risk.wafer_id is None


def test_risk_assessment_score_bounds():
    """Test risk score boundary validation."""
    risk_low = RiskAssessment(
        lot_id="LOT-003",
        risk_score=0.0,
        priority=Priority.P3,
        recommendation=Recommendation.RELEASE,
        confidence=1.0
    )
    assert risk_low.risk_score == 0.0

    risk_high = RiskAssessment(
        lot_id="LOT-004",
        risk_score=100.0,
        priority=Priority.P0,
        recommendation=Recommendation.HOLD,
        confidence=1.0
    )
    assert risk_high.risk_score == 100.0


def test_risk_assessment_empty_anomalies():
    """Test RiskAssessment with empty contributing_anomalies."""
    risk = RiskAssessment(
        lot_id="LOT-005",
        risk_score=10.0,
        priority=Priority.P3,
        recommendation=Recommendation.RELEASE,
        confidence=0.95
    )
    assert risk.contributing_anomalies == []