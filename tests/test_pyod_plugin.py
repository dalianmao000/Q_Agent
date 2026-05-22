"""Tests for PyOD anomaly detection plugin."""

import pytest
import pandas as pd
import numpy as np
from plugins.pyod_plugin import PyODPlugin, DetectionMethod


@pytest.fixture
def plugin():
    return PyODPlugin()


@pytest.fixture
def univariate_data():
    """Generate test data with known anomaly."""
    np.random.seed(42)
    data = np.random.normal(100, 5, 100)
    data[50] = 150  # Introduce anomaly
    return pd.Series(data, name="test_feature")


@pytest.fixture
def multivariate_data():
    """Generate multivariate test data."""
    np.random.seed(42)
    df = pd.DataFrame({
        "feature1": np.random.normal(100, 5, 100),
        "feature2": np.random.normal(200, 10, 100),
        "feature3": np.random.normal(50, 2, 100),
    })
    df.iloc[50] = [150, 280, 70]
    return df


def test_detect_univariate_isolation_forest(plugin, univariate_data):
    """Test univariate anomaly detection with isolation forest."""
    anomalies = plugin.detect_univariate(univariate_data, method="isolation_forest")
    assert len(anomalies) >= 1
    assert all(a.type.value == "univariate" for a in anomalies)


def test_detect_univariate_lof(plugin, univariate_data):
    """Test univariate anomaly detection with LOF."""
    anomalies = plugin.detect_univariate(univariate_data, method="lof")
    assert isinstance(anomalies, list)


def test_detect_multivariate(plugin, multivariate_data):
    """Test multivariate anomaly detection."""
    anomalies = plugin.detect_multivariate(multivariate_data, method="pca_mahalanobis")
    assert isinstance(anomalies, list)
    for a in anomalies:
        assert a.type.value in ["multivariate", "univariate"]


def test_detect_trend_normal_data(plugin):
    """Test trend detection on normal data - should produce few false positives."""
    np.random.seed(42)
    data = pd.Series(np.random.normal(100, 5, 200), name="trend_test")
    anomalies = plugin.detect_trend(data, window=50, threshold=3.0)
    assert len(anomalies) < len(data) * 0.1


def test_detect_trend_with_drift(plugin):
    """Test trend detection with actual drift."""
    np.random.seed(42)
    base = np.random.normal(100, 5, 100).tolist()
    drifted = np.random.normal(120, 5, 100).tolist()
    data = pd.Series(base + drifted, name="drifted_feature")
    anomalies = plugin.detect_trend(data, window=50, threshold=3.0)
    assert len(anomalies) > 0