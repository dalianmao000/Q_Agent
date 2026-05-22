"""Tests for anomaly type definitions."""

import pytest
from datetime import datetime
from core.types.anomaly import Anomaly, AnomalyType, AnomalyList


def test_anomaly_creation():
    """Test creating an Anomaly instance."""
    anomaly = Anomaly(
        id="test-001",
        type=AnomalyType.UNIVARIATE,
        features=["temp_2200", "pressure_150"],
        scores={"temp_2200": 0.8, "pressure_150": 0.2},
        confidence=0.85
    )
    assert anomaly.id == "test-001"
    assert anomaly.type == AnomalyType.UNIVARIATE
    assert len(anomaly.features) == 2
    assert anomaly.confidence == 0.85


def test_anomaly_list_add():
    """Test adding anomalies to AnomalyList."""
    anomaly_list = AnomalyList()
    anomaly = Anomaly(
        id="test-001",
        type=AnomalyType.UNIVARIATE,
        features=["temp"],
        scores={"temp": 0.9},
        confidence=0.9
    )
    anomaly_list.add(anomaly)
    assert anomaly_list.total_count == 1
    assert anomaly_list.high_confidence_count == 1


def test_anomaly_list_filter_by_type():
    """Test filtering anomalies by type."""
    anomaly_list = AnomalyList()
    anomaly1 = Anomaly(
        id="test-001",
        type=AnomalyType.UNIVARIATE,
        features=["temp"],
        scores={"temp": 0.9},
        confidence=0.9
    )
    anomaly2 = Anomaly(
        id="test-002",
        type=AnomalyType.MULTIVARIATE,
        features=["temp", "pressure"],
        scores={"temp": 0.5, "pressure": 0.5},
        confidence=0.7
    )
    anomaly_list.add(anomaly1)
    anomaly_list.add(anomaly2)

    univariate = anomaly_list.get_by_type(AnomalyType.UNIVARIATE)
    assert len(univariate) == 1
    assert univariate[0].id == "test-001"