
import math
from typing import Any

from ops_copilot.anomaly_detection import (
    evaluate_error_rate,
    evaluate_latency,
)
from ops_copilot.data_sources.prometheus import PrometheusClient


def extract_scalar_value(results: list[dict[str, Any]]) -> float | None:
    """Extract one finite value from a Prometheus instant vector.

    Return None when data is missing, ambiguous, or invalid.
    """

    if len(results) != 1:
        return None

    sample = results[0].get("value")

    if not isinstance(sample, (list, tuple)) or len(sample) != 2:
        return None

    try:
        value = float(sample[1])
    except (TypeError, ValueError):
        return None

    if not math.isfinite(value):
        return None

    return value


def assess_prometheus_latency(
    threshold_ms: float = 100.0,
    client: PrometheusClient | None = None,
) -> dict:
    """Assess real Prometheus p95 latency against a threshold."""

    source = client if client is not None else PrometheusClient()

    expression = (
        "histogram_quantile(0.95, "
        "sum by (le) (rate("
        "ops_copilot_http_request_duration_seconds_bucket"
        '{job="ops-copilot-monitoring"}[5m])))'
    )

    try:
        results = source.query(expression)
        p95_seconds = extract_scalar_value(results)

        assessment = evaluate_latency(
            p95_latency_seconds=p95_seconds,
            threshold_ms=threshold_ms,
        )

        return {
            **assessment,
            "query": expression,
            "data_source": "prometheus",
            "is_simulated": False,
            "window": "5m",
        }

    except (OSError, RuntimeError, ValueError) as exc:
        return {
            "status": "insufficient_data",
            "p95_latency_ms": None,
            "threshold_ms": threshold_ms,
            "reason": f"Prometheus latency query failed: {exc}",
            "query": expression,
            "data_source": "prometheus",
            "is_simulated": False,
            "window": "5m",
        }


def assess_prometheus_error_rate(
    threshold_percent: float = 5.0,
    client: PrometheusClient | None = None,
) -> dict:
    """Assess real HTTP 5xx rates using Prometheus measurements."""

    source = client if client is not None else PrometheusClient()

    total_expression = (
        "sum(rate(ops_copilot_http_requests_total"
        '{job="ops-copilot-monitoring"}[5m]))'
    )
    error_expression = (
        "sum(rate(ops_copilot_http_requests_total"
        '{job="ops-copilot-monitoring",status_code=~"5.."}[5m]))'
    )

    base = {
        "data_source": "prometheus",
        "is_simulated": False,
        "window": "5m",
        "total_query": total_expression,
        "error_query": error_expression,
    }

    # Validate configuration before querying.
    if (
        not math.isfinite(threshold_percent)
        or not 0 <= threshold_percent <= 100
    ):
        raise ValueError("Threshold must be between 0 and 100.")

    try:
        total_results = source.query(total_expression)
        error_results = source.query(error_expression)

        total_rate = extract_scalar_value(total_results)
        error_rate = extract_scalar_value(error_results)

        assessment = evaluate_error_rate(
            total_request_rate=total_rate,
            server_error_rate=error_rate,
            threshold_percent=threshold_percent,
        )

        return {
            **assessment,
            **base,
            "total_request_rate": total_rate,
            "server_error_rate": error_rate,
        }

    except (OSError, RuntimeError, ValueError) as exc:
        return {
            "status": "insufficient_data",
            "error_percentage": None,
            "threshold_percent": threshold_percent,
            "reason": f"Prometheus error-rate query failed: {exc}",
            **base,
            "total_request_rate": None,
            "server_error_rate": None,
        }
