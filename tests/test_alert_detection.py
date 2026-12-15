import math

import pytest

from ops_copilot.alert_detection import generate_anomaly_alerts


def make_assessment(status, value_key, value, threshold_key, threshold):
    return {
        "status": status,
        value_key: value,
        threshold_key: threshold,
        "data_source": "prometheus",
        "is_simulated": False,
    }


def test_elevated_error_rate_generates_alert():
    error = make_assessment(
        "elevated", "error_percentage", 8.5,
        "threshold_percent", 5.0,
    )
    latency = make_assessment(
        "normal", "p95_latency_ms", 20.0,
        "threshold_ms", 100.0,
    )

    alerts = generate_anomaly_alerts(error, latency)

    assert len(alerts) == 1
    assert alerts[0]["alert_id"] == "anomaly:http_5xx_error_rate"
    assert alerts[0]["status"] == "firing"
    assert alerts[0]["observed_value"] == 8.5
    assert alerts[0]["threshold"] == 5.0
    assert alerts[0]["unit"] == "%"


def test_elevated_latency_generates_alert():
    error = make_assessment(
        "normal", "error_percentage", 1.0,
        "threshold_percent", 5.0,
    )
    latency = make_assessment(
        "elevated", "p95_latency_ms", 150.0,
        "threshold_ms", 100.0,
    )

    alerts = generate_anomaly_alerts(error, latency)

    assert len(alerts) == 1
    assert alerts[0]["metric"] == "http_p95_latency"
    assert alerts[0]["observed_value"] == 150.0
    assert alerts[0]["unit"] == "ms"


def test_both_elevated_generate_two_alerts():
    error = make_assessment(
        "elevated", "error_percentage", 10.0,
        "threshold_percent", 5.0,
    )
    latency = make_assessment(
        "elevated", "p95_latency_ms", 200.0,
        "threshold_ms", 100.0,
    )

    alerts = generate_anomaly_alerts(error, latency)

    assert len(alerts) == 2
    assert len({alert["alert_id"] for alert in alerts}) == 2


def test_normal_assessments_generate_no_alerts():
    error = make_assessment(
        "normal", "error_percentage", 1.0,
        "threshold_percent", 5.0,
    )
    latency = make_assessment(
        "normal", "p95_latency_ms", 20.0,
        "threshold_ms", 100.0,
    )

    assert generate_anomaly_alerts(error, latency) == []


def test_insufficient_data_generates_no_threshold_alert():
    error = make_assessment(
        "insufficient_data", "error_percentage", None,
        "threshold_percent", 5.0,
    )
    latency = make_assessment(
        "insufficient_data", "p95_latency_ms", None,
        "threshold_ms", 100.0,
    )

    assert generate_anomaly_alerts(error, latency) == []


def test_missing_observed_value_generates_no_alert():
    error = make_assessment(
        "elevated", "error_percentage", None,
        "threshold_percent", 5.0,
    )

    assert generate_anomaly_alerts(error, {}) == []


def test_alert_preserves_source_and_avoids_causation():
    error = make_assessment(
        "elevated", "error_percentage", 8.0,
        "threshold_percent", 5.0,
    )

    alerts = generate_anomaly_alerts(error, {})

    assert alerts[0]["data_source"] == "prometheus"
    assert alerts[0]["is_simulated"] is False
    assert alerts[0]["causation_established"] is False


@pytest.mark.parametrize(
    "observed, threshold",
    [
        (math.nan, 5.0),
        (math.inf, 5.0),
        (-1.0, 5.0),
        (4.0, 5.0),
        (101.0, 5.0),
        (8.0, math.nan),
        (8.0, math.inf),
        (8.0, -1.0),
        (8.0, 101.0),
        ("8.0", 5.0),
        (True, 5.0),
        (8.0, None),
    ],
)
def test_invalid_error_measurements_generate_no_alert(
    observed, threshold
):
    error = make_assessment(
        "elevated",
        "error_percentage",
        observed,
        "threshold_percent",
        threshold,
    )

    assert generate_anomaly_alerts(error, {}) == []


@pytest.mark.parametrize(
    "observed, threshold",
    [
        (math.nan, 100.0),
        (math.inf, 100.0),
        (-10.0, 100.0),
        (50.0, 100.0),
        (150.0, math.nan),
        (150.0, math.inf),
        (150.0, 0.0),
        (150.0, -1.0),
        (None, 100.0),
        ("150.0", 100.0),
        (True, 100.0),
    ],
)
def test_invalid_latency_measurements_generate_no_alert(
    observed, threshold
):
    latency = make_assessment(
        "elevated",
        "p95_latency_ms",
        observed,
        "threshold_ms",
        threshold,
    )

    assert generate_anomaly_alerts({}, latency) == []


def test_alert_is_generated_at_exact_threshold():
    error = make_assessment(
        "elevated",
        "error_percentage",
        5.0,
        "threshold_percent",
        5.0,
    )

    alerts = generate_anomaly_alerts(error, {})

    assert len(alerts) == 1
    assert alerts[0]["observed_value"] == 5.0
    assert alerts[0]["threshold"] == 5.0
