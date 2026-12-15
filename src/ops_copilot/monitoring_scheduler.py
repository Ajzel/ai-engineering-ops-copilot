
import logging
import math
import threading

from ops_copilot.alert_store import SQLiteAlertStore
from ops_copilot.monitoring_runner import run_monitoring_cycle

logger = logging.getLogger(__name__)


def run_monitoring_loop(
    store: SQLiteAlertStore,
    interval_seconds: float = 30.0,
    stop_event: threading.Event | None = None,
    error_threshold_percent: float = 5.0,
    latency_threshold_ms: float = 100.0,
) -> None:
    """Continuously evaluate and persist alerts until stopped."""

    if (
        isinstance(interval_seconds, bool)
        or not isinstance(interval_seconds, (int, float))
        or not math.isfinite(interval_seconds)
        or interval_seconds <= 0
    ):
        raise ValueError("Monitoring interval must be a positive number.")

    if stop_event is None:
        stop_event = threading.Event()

    logger.info(
        "Monitoring started. Polling interval: %s seconds.",
        interval_seconds,
    )

    while not stop_event.is_set():
        try:
            result = run_monitoring_cycle(
                store=store,
                error_threshold_percent=error_threshold_percent,
                latency_threshold_ms=latency_threshold_ms,
            )

            logger.info(
                "Monitoring cycle completed: status=%s, active_alerts=%s",
                result.get("status"),
                result.get("lifecycle", {}).get("active_count", "unavailable"),
            )

        except Exception:
            logger.exception("Monitoring cycle failed.")

        if stop_event.wait(interval_seconds):
            break

    logger.info("Monitoring stopped.")
