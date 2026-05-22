"""DataAgent implementation."""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import pandas as pd
import numpy as np

from core.types.message import AgentMessage, MessageType, AgentContext
from core.config import settings


@dataclass
class DataCleaningConfig:
    """Data cleaning configuration."""
    drop_threshold: float = 0.5
    fill_method: str = "median"
    outlier_threshold: float = 3.0
    min_samples: int = 10


class DataAgent:
    """
    Data preparation specialist agent.

    Responsibilities:
    - Fetch data from MCP servers (MES, SPC)
    - Clean and validate data
    - Perform feature engineering
    - Handle weak labels and missing data
    """

    def __init__(self, config: Optional[DataCleaningConfig] = None):
        self.config = config or DataCleaningConfig()

    async def process(self, message: AgentMessage) -> AgentMessage:
        """Process data preparation request."""
        payload = message.payload
        lot_id = payload.get("lot_id")
        wafer_id = payload.get("wafer_id")
        data_sources = payload.get("data_sources", ["mes", "spc"])

        raw_data = await self._fetch_data(lot_id, wafer_id, data_sources)
        features = self.clean_and_prepare(raw_data)

        return AgentMessage(
            sender="DataAgent",
            receiver="Orchestrator",
            type=MessageType.TASK_RESULT,
            payload={
                "features": features.to_dict() if hasattr(features, 'to_dict') else features,
                "feature_columns": list(features.columns) if hasattr(features, 'columns') else [],
                "lot_id": lot_id,
                "wafer_id": wafer_id,
                "data_quality": self._assess_quality(features)
            },
            context=AgentContext(
                trace_id=message.context.trace_id,
                step=message.context.step + 1
            )
        )

    async def _fetch_data(
        self,
        lot_id: str,
        wafer_id: Optional[str],
        data_sources: List[str]
    ) -> Dict[str, Any]:
        """Fetch data from MCP servers."""
        data = {}

        if "mes" in data_sources:
            from mcp.mes_server import MESMcpServer
            mes_server = MESMcpServer()
            data["mes"] = {
                "parameters": mes_server.get_lot_parameters(lot_id),
                "wafer_list": mes_server.get_wafer_list(lot_id),
                "history": mes_server.get_lot_history(lot_id)
            }
            if wafer_id:
                data["mes"]["wafer_details"] = mes_server.get_wafer_details(wafer_id)

        if "spc" in data_sources:
            from mcp.spc_server import SPCMcpServer
            from datetime import datetime, timedelta

            spc_server = SPCMcpServer()
            now = datetime.now()
            data["spc"] = {
                "control_charts": spc_server.get_control_chart_data(
                    test_item="temperature_2200",
                    start_time=now - timedelta(hours=24),
                    end_time=now
                ),
                "alerts": spc_server.get_spc_alerts(product_line="LINE001")
            }

        return data

    def clean_and_prepare(self, raw_data: Dict[str, Any]) -> pd.DataFrame:
        """Clean raw data and prepare feature DataFrame."""
        parameters = []
        if "mes" in raw_data and "parameters" in raw_data["mes"]:
            for p in raw_data["mes"]["parameters"]:
                parameters.append({
                    "name": p.name,
                    "value": p.value,
                    "timestamp": p.timestamp.isoformat() if hasattr(p, 'timestamp') else None
                })

        if not parameters:
            return pd.DataFrame(columns=["temperature_2200", "pressure_150", "time_duration"])

        df = pd.DataFrame(parameters)

        if "timestamp" in df.columns and "name" in df.columns:
            df = df.pivot(index="timestamp", columns="name", values="value")
            df = df.reset_index()
        else:
            df = pd.DataFrame({
                "value": [p["value"] for p in parameters]
            }, index=range(len(parameters)))

        df = self._clean_dataframe(df)
        return df

    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean DataFrame by handling missing values and outliers."""
        if df.empty:
            return df

        missing_ratio = df.isnull().sum() / len(df)
        cols_to_drop = missing_ratio[missing_ratio > self.config.drop_threshold].index
        df = df.drop(columns=cols_to_drop)

        for col in df.columns:
            if df[col].isnull().any():
                if self.config.fill_method == "median":
                    df[col] = df[col].fillna(df[col].median())
                elif self.config.fill_method == "mean":
                    df[col] = df[col].fillna(df[col].mean())
                else:
                    df[col] = df[col].fillna(0)

        for col in df.select_dtypes(include=[np.number]).columns:
            z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
            df = df[z_scores < self.config.outlier_threshold]

        return df

    def _assess_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Assess data quality."""
        if df.empty:
            return {
                "is_valid": False,
                "reason": "Empty DataFrame"
            }

        return {
            "is_valid": True,
            "row_count": len(df),
            "column_count": len(df.columns),
            "missing_ratio": float(df.isnull().sum().sum() / (len(df) * len(df.columns))),
            "columns": list(df.columns)
        }