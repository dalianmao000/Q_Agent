"""Tests for DataAgent."""

import pytest
from agents.data_agent import DataAgent, DataCleaningConfig
from core.types.message import AgentMessage, MessageType, AgentContext


@pytest.fixture
def agent():
    return DataAgent()


@pytest.fixture
def cleaning_config():
    return DataCleaningConfig(
        drop_threshold=0.5,
        fill_method="median",
        outlier_threshold=3.0
    )


def test_clean_dataframe_no_missing(agent):
    """Test cleaning DataFrame with no missing values."""
    import pandas as pd

    df = pd.DataFrame({
        "temp": [100, 101, 102, 103, 104],
        "pressure": [50, 51, 52, 53, 54]
    })

    cleaned = agent._clean_dataframe(df)
    assert len(cleaned) == 5
    assert list(cleaned.columns) == ["temp", "pressure"]


def test_clean_dataframe_with_missing(agent):
    """Test cleaning DataFrame with missing values."""
    import pandas as pd
    import numpy as np

    df = pd.DataFrame({
        "temp": [100, np.nan, 102, 103, 104],
        "pressure": [50, 51, np.nan, 53, 54]
    })

    cleaned = agent._clean_dataframe(df)
    assert cleaned["temp"].isnull().sum() == 0
    assert cleaned["pressure"].isnull().sum() == 0


def test_clean_dataframe_high_missing(agent):
    """Test dropping columns with high missing ratio."""
    import pandas as pd
    import numpy as np

    df = pd.DataFrame({
        "temp": [100, np.nan, np.nan, np.nan, np.nan],
        "pressure": [50, 51, 52, 53, 54]
    })

    cleaned = agent._clean_dataframe(df)
    assert "temp" not in cleaned.columns
    assert "pressure" in cleaned.columns


def test_assess_quality_valid(agent):
    """Test quality assessment for valid DataFrame."""
    import pandas as pd

    df = pd.DataFrame({
        "temp": [100, 101, 102],
        "pressure": [50, 51, 52]
    })

    quality = agent._assess_quality(df)
    assert quality["is_valid"] is True
    assert quality["row_count"] == 3
    assert quality["column_count"] == 2


def test_assess_quality_empty(agent):
    """Test quality assessment for empty DataFrame."""
    import pandas as pd

    df = pd.DataFrame()
    quality = agent._assess_quality(df)
    assert quality["is_valid"] is False


def test_process_message(agent):
    """Test processing agent message."""
    import pandas as pd
    message = AgentMessage(
        sender="Orchestrator",
        receiver="DataAgent",
        type=MessageType.TASK_REQUEST,
        payload={
            "lot_id": "LOT001",
            "wafer_id": "WAFER001",
            "data_sources": ["mes"]
        },
        context=AgentContext(trace_id="test-trace", step=1)
    )

    result = agent.clean_and_prepare({})
    assert isinstance(result, pd.DataFrame)