
from ops_copilot.server import query_prometheus_metrics


def test_prometheus_tool_success(monkeypatch):
    sample = {
        "metric": {"__name__": "up", "job": "prometheus"},
        "value": [1234567890, "1"],
    }

    monkeypatch.setattr(
        "ops_copilot.server.PrometheusClient.query",
        lambda self, expression: [sample],
    )

    result = query_prometheus_metrics("up")

    assert result["query"] == "up"
    assert result["result_count"] == 1
    assert result["results"] == [sample]
    assert result["data_source"] == "prometheus"
    assert result["is_simulated"] is False


def test_prometheus_tool_rejects_empty_query():
    result = query_prometheus_metrics("   ")

    assert result["error"] == "PromQL expression cannot be empty."


def test_prometheus_tool_handles_connection_error(monkeypatch):
    def failing_query(self, expression):
        raise OSError("Connection refused")

    monkeypatch.setattr(
        "ops_copilot.server.PrometheusClient.query",
        failing_query,
    )

    result = query_prometheus_metrics("up")

    assert "Connection refused" in result["error"]
    assert result["data_source"] == "prometheus"
    assert result["is_simulated"] is False


def test_prometheus_tool_handles_api_error(monkeypatch):
    def failing_query(self, expression):
        raise RuntimeError("Invalid PromQL expression")

    monkeypatch.setattr(
        "ops_copilot.server.PrometheusClient.query",
        failing_query,
    )

    result = query_prometheus_metrics("invalid(")

    assert "Invalid PromQL expression" in result["error"]
    assert result["is_simulated"] is False
