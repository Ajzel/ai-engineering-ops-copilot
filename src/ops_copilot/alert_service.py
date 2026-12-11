import math
from typing import Any

from ops_copilot.alert_lifecycle import reconcile_alerts
from ops_copilot.alert_detection import generate_anomaly_alerts
from ops_copilot.prometheus_anomaly import (
    assess_prometheus_error_rate,
    assess_prometheus_latency,
)


def evaluate_application_alerts(
    error_threshold_percent: float = 5.0,
    latency_threshold_ms: float = 100.0,
    previous_alerts: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:

    """Evaluate real Prometheus metrics and generate alert candidates.

    Does not send notifications, persist alerts, or create incidents.
    """

    if (
        not isinstance(error_threshold_percent, (int, float))
        or isinstance(error_threshold_percent, bool)
        or not isinstance(latency_threshold_ms, (int, float))
        or isinstance(latency_threshold_ms, bool)
        or not math.isfinite(error_threshold_percent)
        or not 0 <= error_threshold_percent <= 100
        or not math.isfinite(latency_threshold_ms)
        or latency_threshold_ms <= 0
    ):
        return {
            "error": "Invalid alert thresholds.",
            "alerts": [],
            "alert_count": 0,
            "data_source": "prometheus",
            "is_simulated": False,
        }

    error_assessment = assess_prometheus_error_rate(
        threshold_percent=error_threshold_percent
    )

    latency_assessment = assess_prometheus_latency(
        threshold_ms=latency_threshold_ms
    )

    alerts = generate_anomaly_alerts(
        error_assessment=error_assessment,
        latency_assessment=latency_assessment,
    )

    lifecycle = None

    if previous_alerts is not None:
        lifecycle = reconcile_alerts(
            active_alerts=previous_alerts,
            new_alerts=alerts,
            assessment_statuses={
                "http_5xx_error_rate": error_assessment["status"],
                "http_p95_latency": latency_assessment["status"],
            },
        )


    return {
        "alerts": alerts,
        "alert_count": len(alerts),
        "lifecycle": lifecycle,
        "error_rate_assessment": error_assessment,
        "latency_assessment": latency_assessment,
        "data_source": "prometheus",
        "is_simulated": False,
        "conclusion": (
            "Threshold-based alert candidates derived from "
            "configured Prometheus monitoring observations. "
            "No incident causation or production impact is established."
        ),
    }
