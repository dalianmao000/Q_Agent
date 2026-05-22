"""Tests for RiskAgent."""

import pytest
from agents.risk_agent import RiskAgent, RiskScoringConfig
from core.types.anomaly import Anomaly, AnomalyType
from core.types.risk import Priority, Recommendation
from core.types.message import AgentMessage, MessageType, AgentContext


@pytest.fixture
def agent():
    return RiskAgent()


@pytest.fixture
def sample_anomalies():
    """Create sample anomalies for testing."""
    return [
        Anomaly(
            id="ano-001",
            type=AnomalyType.UNIVARIATE,
            features=["temp_2200"],
            scores={"temp_2200": 0.9},
            confidence=0.85
        ),
        Anomaly(
            id="ano-002",
            type=AnomalyType.TREND,
            features=["pressure_150"],
            scores={"pressure_150": 0.7},
            confidence=0.75
        ),
        Anomaly(
            id="ano-003",
            type=AnomalyType.MULTIVARIATE,
            features=["temp_2200", "pressure_150"],
            scores={"temp_2200": 0.5, "pressure_150": 0.5},
            confidence=0.9
        )
    ]


def test_assess_risk_with_anomalies(agent, sample_anomalies):
    """Test risk assessment with anomalies."""
    result = agent.assess_risk(
        lot_id="LOT001",
        wafer_id="WAFER001",
        anomalies=sample_anomalies
    )

    assert result.lot_id == "LOT001"
    assert result.wafer_id == "WAFER001"
    assert result.risk_score > 0
    assert result.priority in Priority
    assert result.recommendation in Recommendation


def test_assess_risk_empty_anomalies(agent):
    """Test risk assessment with no anomalies."""
    result = agent.assess_risk(
        lot_id="LOT002",
        wafer_id=None,
        anomalies=[]
    )

    assert result.risk_score == 0.0
    assert result.priority == Priority.P3
    assert result.recommendation == Recommendation.RELEASE


def test_priority_determination(agent):
    """Test priority determination from scores."""
    assert agent._determine_priority(85.0) == Priority.P0
    assert agent._determine_priority(55.0) == Priority.P1
    assert agent._determine_priority(30.0) == Priority.P2
    assert agent._determine_priority(10.0) == Priority.P3


def test_base_score_calculation(agent, sample_anomalies):
    """Test base score calculation."""
    score = agent._calculate_base_score(sample_anomalies)
    assert 0 <= score <= 100
    assert score > 50


def test_context_multiplier(agent, sample_anomalies):
    """Test context multiplier calculation."""
    multiplier = agent._calculate_context_multiplier(sample_anomalies)
    assert multiplier >= 1.0


@pytest.mark.asyncio
async def test_process_message(agent, sample_anomalies):
    """Test processing agent message."""
    message = AgentMessage(
        sender="DetectAgent",
        receiver="RiskAgent",
        type=MessageType.TASK_REQUEST,
        payload={
            "lot_id": "LOT003",
            "wafer_id": "WAFER003",
            "anomalies": [a.model_dump() for a in sample_anomalies]
        },
        context=AgentContext(trace_id="test-trace", step=1)
    )

    result = await agent.process(message)
    assert result.sender == "RiskAgent"
    assert result.type == MessageType.TASK_RESULT
    assert "risk_assessment" in result.payload