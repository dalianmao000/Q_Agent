"""Configuration management for semiconductor quality agent."""

from pydantic import ConfigDict
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = ConfigDict(env_file=".env", env_file_encoding="utf-8")

    # MCP Servers
    mes_server_url: str = "http://localhost:8001"
    spc_server_url: str = "http://localhost:8002"

    # Detection
    anomaly_detection_threshold: float = 0.5
    contamination: float = 0.1
    trend_window_size: int = 100
    trend_threshold: float = 3.0

    # Risk
    risk_score_high_threshold: float = 70.0
    risk_score_medium_threshold: float = 40.0

    # LLM
    llm_model: str = "qwen2.5-14b"
    llm_base_url: str = "http://localhost:8000"
    llm_temperature: float = 0.1
    llm_max_tokens: int = 2048

    # Database
    db_path: str = "./data/quality.db"

    # Logging
    log_level: str = "INFO"


# Global settings instance
settings = Settings()