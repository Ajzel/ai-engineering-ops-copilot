
import math

import pytest

from ops_copilot.anomaly_detection import evaluate_error_rate, evaluate_latency


def test_normal_error_rate():
    result = evaluate_error_rate(100, 2)

    assert result["status"] == "normal"
    assert result["error_percentage"] == 2.0


def test_elevated_error_rate():
    result = evaluate_error_rate(100, 8)

    assert result["status"] == "elevated"
    assert result["error_percentage"] == 8.0


def test_threshold_boundary():
    result = evaluate_error_rate(100, 5)

    assert result["status"] == "elevated"
    assert result["error_percentage"] == 5.0


@pytest.mark.parametrize(
    "total_rate,error_rate",
    [
        (None, 0),
        (0, 0),
        (-1, 0),
        (100, None),
        (100, -1),
        (100, 101),
        (math.nan, 1),
        (math.inf, 1),
    ],
)
def test_insufficient_data(total_rate, error_rate):
    result = evaluate_error_rate(total_rate, error_rate)

    assert result["status"] == "insufficient_data"
    assert result["error_percentage"] is None


@pytest.mark.parametrize("threshold", [-1, 101, math.nan, math.inf])
def test_invalid_threshold(threshold):
    with pytest.raises(ValueError):
        evaluate_error_rate(100, 5, threshold)


def test_normal_latency():
    result = evaluate_latency(0.020)

    assert result["status"] == "normal"
    assert result["p95_latency_ms"] == 20.0


def test_elevated_latency():
    result = evaluate_latency(0.150)

    assert result["status"] == "elevated"
    assert result["p95_latency_ms"] == 150.0


def test_latency_threshold_boundary():
    result = evaluate_latency(0.100)

    assert result["status"] == "elevated"
    assert result["p95_latency_ms"] == 100.0


def test_invalid_latency_measurement():
    result = evaluate_latency(None)

    assert result["status"] == "insufficient_data"
    assert result["p95_latency_ms"] is None


def test_invalid_latency_threshold():
    with pytest.raises(ValueError):
        evaluate_latency(0.020, threshold_ms=-1)
