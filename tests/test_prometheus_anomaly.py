
import math

import pytest

from ops_copilot.prometheus_anomaly import (
    extract_scalar_value,
    assess_prometheus_latency,
    assess_prometheus_error_rate,
)


def test_extract_valid_scalar():
    results = [
        {"metric": {}, "value": [1234567890, "0.06667"]}
    ]

    assert extract_scalar_value(results) == pytest.approx(0.06667)


def test_extract_empty_vector():
    assert extract_scalar_value([]) is None


def test_extract_multiple_series():
    results = [
        {"metric": {"status_code": "200"}, "value": [1, "1"]},
        {"metric": {"status_code": "404"}, "value": [1, "2"]},
    ]

    assert extract_scalar_value(results) is None


@pytest.mark.parametrize(
    "value",
    ["NaN", "+Inf", "-Inf", "invalid", None],
)
def test_extract_invalid_values(value):
    results = [{"metric": {}, "value": [1, value]}]

    assert extract_scalar_value(results) is None


def test_extract_malformed_sample():
    assert extract_scalar_value([{"metric": {}}]) is None


def test_extract_numeric_value():
    results = [{"metric": {}, "value": [1, 0.025]}]

    assert extract_scalar_value(results) == pytest.approx(0.025)


class FakePrometheusClient:
    def __init__(self, results=None, error=None):
        self.results = results if results is not None else []
        self.error = error

    def query(self, expression):
        if self.error:
            raise self.error
        return self.results


def test_prometheus_latency_normal():
    client = FakePrometheusClient(
        results=[{"metric": {}, "value": [1, "0.020"]}]
    )

    result = assess_prometheus_latency(client=client)

    assert result["status"] == "normal"
    assert result["p95_latency_ms"] == 20.0
    assert result["is_simulated"] is False


def test_prometheus_latency_elevated():
    client = FakePrometheusClient(
        results=[{"metric": {}, "value": [1, "0.150"]}]
    )

    result = assess_prometheus_latency(client=client)

    assert result["status"] == "elevated"
    assert result["p95_latency_ms"] == 150.0


def test_prometheus_latency_missing_data():
    result = assess_prometheus_latency(
        client=FakePrometheusClient(results=[])
    )

    assert result["status"] == "insufficient_data"
    assert result["p95_latency_ms"] is None


def test_prometheus_latency_connection_error():
    result = assess_prometheus_latency(
        client=FakePrometheusClient(
            error=OSError("Connection refused")
        )
    )

    assert result["status"] == "insufficient_data"
    assert "Connection refused" in result["reason"]


def test_prometheus_error_rate_elevated():
    class Client:
        def query(self, expression):
            value = "0.08" if 'status_code=~"5.."' in expression else "1.0"
            return [{"metric": {}, "value": [1, value]}]

    result = assess_prometheus_error_rate(client=Client())

    assert result["status"] == "elevated"
    assert result["error_percentage"] == 8.0
    assert result["is_simulated"] is False


def test_prometheus_error_rate_normal():
    class Client:
        def query(self, expression):
            value = "0.02" if 'status_code=~"5.."' in expression else "1.0"
            return [{"metric": {}, "value": [1, value]}]

    result = assess_prometheus_error_rate(client=Client())

    assert result["status"] == "normal"
    assert result["error_percentage"] == 2.0


def test_prometheus_error_rate_missing_5xx_series():
    class Client:
        def query(self, expression):
            if 'status_code=~"5.."' in expression:
                return []
            return [{"metric": {}, "value": [1, "1.0"]}]

    result = assess_prometheus_error_rate(client=Client())

    assert result["status"] == "insufficient_data"
    assert result["error_percentage"] is None
    assert result["server_error_rate"] is None


def test_prometheus_error_rate_zero_traffic():
    class Client:
        def query(self, expression):
            return [{"metric": {}, "value": [1, "0"]}]

    result = assess_prometheus_error_rate(client=Client())

    assert result["status"] == "insufficient_data"


def test_prometheus_error_rate_connection_failure():
    class Client:
        def query(self, expression):
            raise OSError("Connection refused")

    result = assess_prometheus_error_rate(client=Client())

    assert result["status"] == "insufficient_data"
    assert "Connection refused" in result["reason"]
