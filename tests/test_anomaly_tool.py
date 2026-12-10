
import math

import pytest

from ops_copilot.server import assess_application_anomalies


def test_anomaly_tool_normal(monkeypatch):
    monkeypatch.setattr(
        "ops_copilot.server.assess_prometheus_error_rate",
        lambda threshold_percent: {
            "status": "normal",
            "error_percentage": 1.0,
        },
    )

    monkeypatch.setattr(
        "ops_copilot.server.assess_prometheus_latency",
        lambda threshold_ms: {
            "status": "normal",
            "p95_latency_ms": 20.0,
        },
    )

    result = assess_application_anomalies()

    assert result["error_rate_assessment"]["status"] == "normal"
    assert result["latency_assessment"]["status"] == "normal"
    assert result["data_source"] == "prometheus"
    assert result["is_simulated"] is False


def test_anomaly_tool_elevated(monkeypatch):
    monkeypatch.setattr(
        "ops_copilot.server.assess_prometheus_error_rate",
        lambda threshold_percent: {"status": "elevated"},
    )

    monkeypatch.setattr(
        "ops_copilot.server.assess_prometheus_latency",
        lambda threshold_ms: {"status": "elevated"},
    )

    result = assess_application_anomalies(
        error_threshold_percent=5.0,
        latency_threshold_ms=100.0,
    )

    assert result["error_rate_assessment"]["status"] == "elevated"
    assert result["latency_assessment"]["status"] == "elevated"


def test_anomaly_tool_insufficient_data(monkeypatch):
    monkeypatch.setattr(
        "ops_copilot.server.assess_prometheus_error_rate",
        lambda threshold_percent: {
            "status": "insufficient_data"
        },
    )

    monkeypatch.setattr(
        "ops_copilot.server.assess_prometheus_latency",
        lambda threshold_ms: {
            "status": "insufficient_data"
        },
    )

    result = assess_application_anomalies()

    assert result["error_rate_assessment"]["status"] == "insufficient_data"
    assert result["latency_assessment"]["status"] == "insufficient_data"


@pytest.mark.parametrize(
    "error_threshold,latency_threshold",
    [
        (-1, 100),
        (101, 100),
        (math.nan, 100),
        (math.inf, 100),
        (5, 0),
        (5, -1),
        (5, math.nan),
        (5, math.inf),
    ],
)
def test_anomaly_tool_invalid_thresholds(
    monkeypatch,
    error_threshold,
    latency_threshold,
):
    def unexpected_call(**kwargs):
        pytest.fail("Prometheus should not be queried for invalid thresholds")

    monkeypatch.setattr(
        "ops_copilot.server.assess_prometheus_error_rate",
        unexpected_call,
    )
    monkeypatch.setattr(
        "ops_copilot.server.assess_prometheus_latency",
        unexpected_call,
    )

    result = assess_application_anomalies(
        error_threshold_percent=error_threshold,
        latency_threshold_ms=latency_threshold,
    )

    assert result["error"] == "Invalid anomaly thresholds."
    assert result["is_simulated"] is False
