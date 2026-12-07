
import math


def evaluate_error_rate(
    total_request_rate: float | None,
    server_error_rate: float | None,
    threshold_percent: float = 5.0,
) -> dict:
    """Evaluate an observed HTTP 5xx rate against a threshold.

    Rates are measured in requests per second.
    The threshold is a percentage, not an absolute request rate.
    """

    if not math.isfinite(threshold_percent) or not 0 <= threshold_percent <= 100:
        raise ValueError("Threshold must be between 0 and 100.")

    if (
        total_request_rate is None
        or server_error_rate is None
        or not math.isfinite(total_request_rate)
        or not math.isfinite(server_error_rate)
        or total_request_rate <= 0
        or server_error_rate < 0
        or server_error_rate > total_request_rate
    ):
        return {
            "status": "insufficient_data",
            "error_percentage": None,
            "threshold_percent": threshold_percent,
            "reason": "Missing, invalid, or inconsistent request rates.",
        }

    error_percentage = 100 * server_error_rate / total_request_rate

    return {
        "status": (
            "elevated"
            if error_percentage >= threshold_percent
            else "normal"
        ),
        "error_percentage": round(error_percentage, 4),
        "threshold_percent": threshold_percent,
        "reason": "Compared observed HTTP 5xx rate with the configured threshold.",
    }


def evaluate_latency(
    p95_latency_seconds: float | None,
    threshold_ms: float = 100.0,
) -> dict:
    """Evaluate p95 HTTP latency against a configured threshold."""

    if not math.isfinite(threshold_ms) or threshold_ms <= 0:
        raise ValueError("Latency threshold must be positive and finite.")

    if (
        p95_latency_seconds is None
        or not math.isfinite(p95_latency_seconds)
        or p95_latency_seconds < 0
    ):
        return {
            "status": "insufficient_data",
            "p95_latency_ms": None,
            "threshold_ms": threshold_ms,
            "reason": "Missing or invalid p95 latency measurement.",
        }

    latency_ms = p95_latency_seconds * 1000

    return {
        "status": (
            "elevated"
            if latency_ms >= threshold_ms
            else "normal"
        ),
        "p95_latency_ms": round(latency_ms, 4),
        "threshold_ms": threshold_ms,
        "reason": "Compared observed p95 latency with the configured threshold.",
    }
