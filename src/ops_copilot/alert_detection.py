import math
from typing import Any


def generate_anomaly_alerts(
    error_assessment: dict[str, Any],
    latency_assessment: dict[str, Any],
) -> list[dict[str, Any]]:
    """Generate alert candidates from elevated anomaly assessments.

    This function does not query Prometheus or send notifications.
    """

    alerts = []

    assessments = [
        (
            "http_5xx_error_rate",
            error_assessment,
            "error_percentage",
            "threshold_percent",
            "%",
        ),
        (
            "http_p95_latency",
            latency_assessment,
            "p95_latency_ms",
            "threshold_ms",
            "ms",
        ),
    ]

    for metric, assessment, value_key, threshold_key, unit in assessments:
        if assessment.get("status") != "elevated":
            continue

        observed_value = assessment.get(value_key)
        threshold = assessment.get(threshold_key)
        if (
            isinstance(observed_value, bool)
            or isinstance(threshold, bool)
            or not isinstance(observed_value, (int, float))
            or not isinstance(threshold, (int, float))
        ):
            continue

        if (
            not math.isfinite(observed_value)
            or not math.isfinite(threshold)
            or observed_value < 0
            or threshold < 0
            or observed_value < threshold
        ):
            continue

        if metric == "http_5xx_error_rate" and (
            observed_value > 100 or threshold > 100
        ):
            continue

        if metric == "http_p95_latency" and threshold == 0:
            continue


        alerts.append(
            {
                "alert_id": f"anomaly:{metric}",
                "metric": metric,
                "status": "firing",
                "observed_value": observed_value,
                "threshold": threshold,
                "unit": unit,
                "data_source": assessment.get("data_source"),
                "is_simulated": assessment.get("is_simulated"),
                "description": (
                    "Observed metric met or exceeded its "
                    "configured anomaly threshold."
                ),
                "causation_established": False,
            }
        )

    return alerts
