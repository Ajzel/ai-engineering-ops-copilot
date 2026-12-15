
from typing import Any

from ops_copilot.alert_service import evaluate_application_alerts
from ops_copilot.alert_store import SQLiteAlertStore
from ops_copilot.persistent_alerts import persist_alert_lifecycle


def run_monitoring_cycle(
    store: SQLiteAlertStore,
    error_threshold_percent: float = 5.0,
    latency_threshold_ms: float = 100.0,
) -> dict[str, Any]:
    """Run one Prometheus evaluation and persist its alert lifecycle."""

    store.initialize()

    evaluation = evaluate_application_alerts(
        error_threshold_percent=error_threshold_percent,
        latency_threshold_ms=latency_threshold_ms,
    )

    if "error" in evaluation:
        return {
            "status": "error",
            "error": evaluation["error"],
            "evaluation": evaluation,
            "persistence": "not_performed",
            "is_simulated": False,
        }

    error_assessment = evaluation.get("error_rate_assessment")
    latency_assessment = evaluation.get("latency_assessment")

    if not isinstance(error_assessment, dict) or not isinstance(
        latency_assessment, dict
    ):
        return {
            "status": "error",
            "error": "Metric assessments are missing or invalid.",
            "evaluation": evaluation,
            "persistence": "not_performed",
            "is_simulated": False,
        }

    assessment_statuses = {
        "http_5xx_error_rate": error_assessment.get("status"),
        "http_p95_latency": latency_assessment.get("status"),
    }

    if not all(
        isinstance(status, str) and status
        for status in assessment_statuses.values()
    ):
        return {
            "status": "error",
            "error": "Metric assessment statuses are missing or invalid.",
            "evaluation": evaluation,
            "persistence": "not_performed",
            "is_simulated": False,
        }

    lifecycle = persist_alert_lifecycle(
        store=store,
        new_alerts=evaluation["alerts"],
        assessment_statuses=assessment_statuses,
    )

    return {
        "status": "success",
        "evaluation": evaluation,
        "lifecycle": lifecycle,
        "data_source": "prometheus",
        "is_simulated": False,
    }
