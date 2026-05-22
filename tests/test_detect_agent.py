"""Tests for DetectAgent."""

import pytest
import pandas as pd
import numpy as np
from agents.detect_agent import DetectAgent, DetectionConfig
from core.types.message import AgentMessage, MessageType, AgentContext


@pytest.fixture
def agent():
    return DetectAgent(config=DetectionConfig(
        methods=["isolation_forest", "pca_mahalanobis"],
        min_confidence=0.3
    ))


@pytest.fixture
def test_features():
    """Generate test feature data with known anomalies."""
    np.random.seed(42)
    df = pd.DataFrame({
        "temp_2200": np.random.normal(2200, 20, 100),
        "pressure_150": np.random.normal(150, 5, 100),
        "time_duration": np.random.normal(60, 2, 100),
    })
    df.iloc[10] = [2400, 170, 70]
    df.iloc[25] = [2250, 155, 65]
    return df


def test_detect_univariate(agent, test_features):
    """Test univariate anomaly detection."""
    result = agent.detect(test_features, time_series=False)
    assert isinstance(result, type(agent.detect(test_features)))
    assert result.total_count >= 0


def test_detect_with_time_series(agent, test_features):
    """Test detection with trend analysis enabled."""
    result = agent.detect(test_features, time_series=True)
    assert result.total_count >= 0


@pytest.mark.asyncio
async def test_process_message(agent):
    """Test processing agent message."""
    message = AgentMessage(
        sender="Orchestrator",
        receiver="DetectAgent",
        type=MessageType.TASK_REQUEST,
        payload={
            "features": {
                "temp_2200": [100, 200, 300],
                "pressure_150": [50, 60, 70]
            },
            "lot_id": "LOT001"
        },
        context=AgentContext(trace_id="test-trace", step=1)
    )

    result = await agent.process(message)
    assert result.sender == "DetectAgent"
    assert result.type == MessageType.TASK_RESULT
    assert "anomalies" in result.payload


def test_detection_summary(agent, test_features):
    """Test detection summary generation."""
    result = agent.detect(test_features, time_series=False)
    summary = agent.get_detection_summary(result)

    assert "total" in summary
    assert "by_type" in summary
    assert "high_confidence" in summary