
import io
import json

import pytest

from ops_copilot.data_sources.prometheus import PrometheusClient


class FakeResponse:
    def __init__(self, payload):
        self.body = io.BytesIO(json.dumps(payload).encode("utf-8"))

    def __enter__(self):
        return self.body

    def __exit__(self, exc_type, exc_value, traceback):
        self.body.close()


def test_prometheus_client_success(monkeypatch):
    payload = {
        "status": "success",
        "data": {
            "resultType": "vector",
            "result": [
                {
                    "metric": {"__name__": "up", "job": "prometheus"},
                    "value": [1234567890, "1"],
                }
            ],
        },
    }

    def fake_urlopen(url, timeout):
        assert "/api/v1/query?" in url
        assert "query=up" in url
        assert timeout == 10
        return FakeResponse(payload)

    monkeypatch.setattr(
        "ops_copilot.data_sources.prometheus.urlopen",
        fake_urlopen,
    )

    results = PrometheusClient().query("up")

    assert len(results) == 1
    assert results[0]["value"][1] == "1"


def test_prometheus_client_api_error(monkeypatch):
    payload = {
        "status": "error",
        "error": "Invalid PromQL expression",
    }

    monkeypatch.setattr(
        "ops_copilot.data_sources.prometheus.urlopen",
        lambda url, timeout: FakeResponse(payload),
    )

    with pytest.raises(RuntimeError, match="Prometheus query failed"):
        PrometheusClient().query("invalid(")


def test_prometheus_client_rejects_non_vector(monkeypatch):
    payload = {
        "status": "success",
        "data": {
            "resultType": "scalar",
            "result": [1234567890, "1"],
        },
    }

    monkeypatch.setattr(
        "ops_copilot.data_sources.prometheus.urlopen",
        lambda url, timeout: FakeResponse(payload),
    )

    with pytest.raises(ValueError, match="instant-vector"):
        PrometheusClient().query("scalar(1)")
