"""Tests for configuration management."""

import pytest
from core.config import Settings


def test_default_settings():
    """Test default settings values."""
    settings = Settings()
    assert settings.mes_server_url == "http://localhost:8001"
    assert settings.spc_server_url == "http://localhost:8002"
    assert settings.anomaly_detection_threshold == 0.5


def test_detection_thresholds():
    """Test detection threshold settings."""
    settings = Settings()
    assert settings.risk_score_high_threshold == 70.0
    assert settings.risk_score_medium_threshold == 40.0
    assert settings.trend_window_size == 100


def test_llm_settings():
    """Test LLM settings."""
    settings = Settings()
    assert settings.llm_model == "qwen2.5-14b"
    assert settings.llm_temperature == 0.1


def test_database_path():
    """Test database path setting."""
    settings = Settings()
    assert settings.db_path == "./data/quality.db"


def test_log_level():
    """Test log level setting."""
    settings = Settings()
    assert settings.log_level == "INFO"