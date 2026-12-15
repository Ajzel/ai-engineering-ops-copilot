import math

import pytest

from ops_copilot.alert_service import evaluate_application_alerts


def mock_assessment(status, value_key, value, threshold_key, threshold):
    return {
        "status": status,
        value_key: value,
        threshold_key: threshold,
        "data_source": "prometheus",
        "is_simulated": False,
    }


@pytest.fixture
def mock_prometheus(monkeypatch):
    def configure(error_status, latency_status):
        def fake_error(threshold_percent):
            value = 8.0 if error_status == "elevated" else 1.0
            if error_status == "insufficient_data":
                value = None

            return mock_assessment(
                error_status,
                "error_percentage",
                value,
                "threshold_percent",
                threshold_percent,
            )

        def fake_latency(threshold_ms):
            value = 150.0 if latency_status == "elevated" else 20.0
            if latency_status == "insufficient_data":
                value = None

            return mock_assessment(
                latency_status,
                "p95_latency_ms",
                value,
                "threshold_ms",
                threshold_ms,
            )

        monkeypatch.setattr(
            "ops_copilot.alert_service.assess_prometheus_error_rate",
            fake_error,
        )
        monkeypatch.setattr(
            "ops_copilot.alert_service.assess_prometheus_latency",
            fake_latency,
        )

    return configure


@pytest.mark.parametrize(
    "error_status,latency_status,expected_count",
    [
        ("normal", "normal", 0),
        ("elevated", "normal", 1),
        ("normal", "elevated", 1),
        ("elevated", "elevated", 2),
        ("insufficient_data", "normal", 0),
        ("normal", "insufficient_data", 0),
        ("insufficient_data", "elevated", 1),
        ("elevated", "insufficient_data", 1),
    ],
)
def test_alert_service_status_combinations(
    mock_prometheus,
    error_status,
    latency_status,
    expected_count,
):
    mock_prometheus(error_status, latency_status)

    result = evaluate_application_alerts()

    assert result["alert_count"] == expected_count
    assert len(result["alerts"]) == expected_count
    assert result["data_source"] == "prometheus"
    assert result["is_simulated"] is False
    assert result["error_rate_assessment"]["status"] == error_status
    assert result["latency_assessment"]["status"] == latency_status


def test_alert_service_forwards_custom_thresholds(
    monkeypatch,
):
    received = {}

    def fake_error(threshold_percent):
        received["error"] = threshold_percent
        return mock_assessment(
            "normal",
            "error_percentage",
            1.0,
            "threshold_percent",
            threshold_percent,
        )

    def fake_latency(threshold_ms):
        received["latency"] = threshold_ms
        return mock_assessment(
            "normal",
            "p95_latency_ms",
            20.0,
            "threshold_ms",
            threshold_ms,
        )

    monkeypatch.setattr(
        "ops_copilot.alert_service.assess_prometheus_error_rate",
        fake_error,
    )
    monkeypatch.setattr(
        "ops_copilot.alert_service.assess_prometheus_latency",
        fake_latency,
    )

    result = evaluate_application_alerts(
        error_threshold_percent=10.0,
        latency_threshold_ms=250.0,
    )

    assert received == {
        "error": 10.0,
        "latency": 250.0,
    }
    assert result["alert_count"] == 0


def test_alert_service_never_claims_causation(
    mock_prometheus,
):
    mock_prometheus("elevated", "elevated")

    result = evaluate_application_alerts()

    assert result["alert_count"] == 2
    assert "No incident causation" in result["conclusion"]
    assert all(
        alert["causation_established"] is False
        for alert in result["alerts"]
    )


@pytest.mark.parametrize(
    "error_threshold,latency_threshold",
    [
        (-1.0, 100.0),
        (101.0, 100.0),
        (math.nan, 100.0),
        (math.inf, 100.0),
        (-math.inf, 100.0),
        (True, 100.0),
        (None, 100.0),
        ("5", 100.0),
        (5.0, 0.0),
        (5.0, -1.0),
        (5.0, math.nan),
        (5.0, math.inf),
        (5.0, -math.inf),
        (5.0, True),
        (5.0, None),
        (5.0, "100"),
    ],
)
def test_invalid_thresholds_skip_prometheus(
    monkeypatch,
    error_threshold,
    latency_threshold,
):
    def unexpected_query(**kwargs):
        pytest.fail(
            "Prometheus assessment must not run for invalid thresholds"
        )

    monkeypatch.setattr(
        "ops_copilot.alert_service.assess_prometheus_error_rate",
        unexpected_query,
    )
    monkeypatch.setattr(
        "ops_copilot.alert_service.assess_prometheus_latency",
        unexpected_query,
    )

    result = evaluate_application_alerts(
        error_threshold_percent=error_threshold,
        latency_threshold_ms=latency_threshold,
    )

    assert result["error"] == "Invalid alert thresholds."
    assert result["alerts"] == []
    assert result["alert_count"] == 0
    assert result["data_source"] == "prometheus"
    assert result["is_simulated"] is False


@pytest.mark.parametrize(
    "error_threshold,latency_threshold",
    [
        (0.0, 100.0),
        (100.0, 100.0),
        (5.0, 0.001),
    ],
)
def test_valid_threshold_boundaries(
    mock_prometheus,
    error_threshold,
    latency_threshold,
):
    mock_prometheus("normal", "normal")

    result = evaluate_application_alerts(
        error_threshold_percent=error_threshold,
        latency_threshold_ms=latency_threshold,
    )

    assert "error" not in result
    assert result["error_rate_assessment"]["threshold_percent"] == error_threshold
    assert result["latency_assessment"]["threshold_ms"] == latency_threshold


def test_lifecycle_is_optional(mock_prometheus):
    mock_prometheus("elevated", "normal")

    result = evaluate_application_alerts()

    assert result["alert_count"] == 1
    assert result["lifecycle"] is None


def test_lifecycle_creates_new_alert(mock_prometheus):
    mock_prometheus("elevated", "normal")

    result = evaluate_application_alerts(
        previous_alerts={}
    )

    lifecycle = result["lifecycle"]

    assert lifecycle["active_count"] == 1
    assert lifecycle["events"] == [
        {
            "alert_id": "anomaly:http_5xx_error_rate",
            "event": "firing",
        }
    ]


def test_lifecycle_deduplicates_repeated_alert(mock_prometheus):
    mock_prometheus("elevated", "normal")

    first = evaluate_application_alerts(
        previous_alerts={}
    )

    second = evaluate_application_alerts(
        previous_alerts=first["lifecycle"]["active_alerts"]
    )

    assert second["lifecycle"]["active_count"] == 1
    assert second["lifecycle"]["events"] == [
        {
            "alert_id": "anomaly:http_5xx_error_rate",
            "event": "unchanged",
        }
    ]


def test_lifecycle_resolves_and_preserves_missing_data(
    mock_prometheus,
):
    mock_prometheus("elevated", "elevated")

    first = evaluate_application_alerts(
        previous_alerts={}
    )

    assert first["lifecycle"]["active_count"] == 2

    # Error rate returns to normal, but latency data disappears.
    mock_prometheus("normal", "insufficient_data")

    second = evaluate_application_alerts(
        previous_alerts=first["lifecycle"]["active_alerts"]
    )

    lifecycle = second["lifecycle"]

    assert lifecycle["active_count"] == 1
    assert (
        "anomaly:http_p95_latency"
        in lifecycle["active_alerts"]
    )
    assert (
        "anomaly:http_5xx_error_rate"
        not in lifecycle["active_alerts"]
    )

    events = {
        event["alert_id"]: event["event"]
        for event in lifecycle["events"]
    }

    assert events == {
        "anomaly:http_5xx_error_rate": "resolved",
        "anomaly:http_p95_latency": "data_unavailable",
    }
