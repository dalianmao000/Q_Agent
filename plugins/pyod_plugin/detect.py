"""PyOD anomaly detection implementation."""

from enum import Enum
from typing import List, Optional, Dict, Any
import numpy as np
import pandas as pd

try:
    from pyod.models import IForest, LOF, PCA
    PYOD_AVAILABLE = True
except ImportError:
    PYOD_AVAILABLE = False

from core.types.anomaly import Anomaly, AnomalyType
from core.config import settings


class DetectionMethod(str, Enum):
    """Supported detection methods."""
    ISOLATION_FOREST = "isolation_forest"
    LOF = "lof"
    PCA_MAHALANOBIS = "pca_mahalanobis"
    ADWIN = "adwin"


class PyODPlugin:
    """PyOD-based anomaly detection plugin."""

    def __init__(self):
        self.contamination = settings.contamination
        self.threshold = settings.anomaly_detection_threshold

    def detect_univariate(
        self,
        data: pd.Series,
        method: str = "isolation_forest"
    ) -> List[Anomaly]:
        """Detect univariate anomalies in a single feature time series."""
        if not PYOD_AVAILABLE:
            return self._mock_univariate_detection(data, method)

        X = data.values.reshape(-1, 1)

        if method == DetectionMethod.ISOLATION_FOREST.value:
            model = IForest(contamination=self.contamination, random_state=42)
        elif method == DetectionMethod.LOF.value:
            model = LOF(contamination=self.contamination)
        else:
            model = IForest(contamination=self.contamination, random_state=42)

        model.fit(X)
        scores = model.decision_scores_
        labels = model.predict(X)

        anomalies = []
        for i, (label, score) in enumerate(zip(labels, scores)):
            if label == 1:
                confidence = min(1.0, score / max(scores) if max(scores) > 0 else 0.5)
                anomaly = Anomaly(
                    id=f"univariate-{data.name}-{i}",
                    type=AnomalyType.UNIVARIATE,
                    features=[data.name],
                    scores={data.name: float(score)},
                    confidence=float(confidence)
                )
                anomalies.append(anomaly)

        return anomalies

    def detect_multivariate(
        self,
        data: pd.DataFrame,
        method: str = "pca_mahalanobis"
    ) -> List[Anomaly]:
        """Detect multivariate anomalies across multiple features."""
        if not PYOD_AVAILABLE:
            return self._mock_multivariate_detection(data, method)

        X = data.values
        model = PCA(contamination=self.contamination)
        model.fit(X)
        scores = model.decision_scores_
        labels = model.predict(X)

        feature_contributions = self._compute_pca_contributions(model, data.columns)

        anomalies = []
        for i, (label, score) in enumerate(zip(labels, scores)):
            if label == 1:
                confidence = min(1.0, score / max(scores) if max(scores) > 0 else 0.5)
                top_features = sorted(
                    feature_contributions.items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:3]
                anomaly = Anomaly(
                    id=f"multivariate-{i}",
                    type=AnomalyType.MULTIVARIATE,
                    features=[f[0] for f in top_features],
                    scores={f[0]: f[1] for f in top_features},
                    confidence=float(confidence)
                )
                anomalies.append(anomaly)

        return anomalies

    def detect_trend(
        self,
        data: pd.Series,
        window: int = 100,
        threshold: float = 3.0
    ) -> List[Anomaly]:
        """Detect trend anomalies using statistical process control."""
        if len(data) < window:
            return []

        anomalies = []
        rolling_mean = data.rolling(window=window).mean()
        rolling_std = data.rolling(window=window).std()

        for i in range(window, len(data)):
            if pd.isna(rolling_std[i]) or rolling_std[i] == 0:
                continue

            z_score = (data.iloc[i] - rolling_mean.iloc[i]) / rolling_std[i]

            if abs(z_score) > threshold:
                confidence = min(1.0, abs(z_score) / (threshold * 2))
                anomaly = Anomaly(
                    id=f"trend-{data.name}-{i}",
                    type=AnomalyType.TREND,
                    features=[data.name],
                    scores={"z_score": float(abs(z_score))},
                    confidence=float(confidence)
                )
                anomalies.append(anomaly)

        return anomalies

    def _compute_pca_contributions(
        self,
        model,
        feature_names
    ) -> Dict[str, float]:
        """Compute feature contributions from PCA model."""
        loadings = model.components_
        importances = np.abs(loadings[0])
        total = np.sum(importances)
        contributions = {
            name: float(imp / total) if total > 0 else 0.0
            for name, imp in zip(feature_names, importances)
        }
        return contributions

    def _mock_univariate_detection(
        self,
        data: pd.Series,
        method: str
    ) -> List[Anomaly]:
        """Mock detection when PyOD is not available."""
        mean_val = data.mean()
        std_val = data.std()
        anomalies = []

        for i, val in enumerate(data):
            if abs(val - mean_val) > 2 * std_val:
                confidence = min(1.0, abs(val - mean_val) / (3 * std_val))
                anomalies.append(Anomaly(
                    id=f"mock-univariate-{data.name}-{i}",
                    type=AnomalyType.UNIVARIATE,
                    features=[data.name],
                    scores={data.name: confidence},
                    confidence=confidence
                ))

        return anomalies

    def _mock_multivariate_detection(
        self,
        data: pd.DataFrame,
        method: str
    ) -> List[Anomaly]:
        """Mock multivariate detection when PyOD is not available."""
        anomalies = []
        mean = data.mean()
        cov = data.cov()

        try:
            cov_inv = np.linalg.inv(cov.values)
        except np.linalg.LinAlgError:
            return []

        for i in range(len(data)):
            diff = data.iloc[i].values - mean.values
            dist = np.sqrt(np.dot(np.dot(diff, cov_inv), diff))

            if dist > 2.5:
                confidence = min(1.0, dist / 5.0)
                anomalies.append(Anomaly(
                    id=f"mock-multivariate-{i}",
                    type=AnomalyType.MULTIVARIATE,
                    features=list(data.columns[:3]),
                    scores={col: 0.33 for col in data.columns[:3]},
                    confidence=confidence
                ))

        return anomalies