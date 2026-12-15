import argparse
import logging
from pathlib import Path

from ops_copilot.alert_store import SQLiteAlertStore
from ops_copilot.monitoring_scheduler import run_monitoring_loop

logger = logging.getLogger(__name__)


def main() -> None:
    """Launch the independent monitoring scheduler."""

    parser = argparse.ArgumentParser(
        description="Run the AI Engineering Ops Copilot monitor."
    )

    parser.add_argument(
        "--interval",
        type=float,
        default=30.0,
        help="Monitoring interval in seconds (default: 30).",
    )

    parser.add_argument(
        "--database",
        type=Path,
        default=Path("data/alerts.db"),
        help="SQLite alert database path.",
    )

    parser.add_argument(
        "--error-threshold",
        type=float,
        default=5.0,
        help="HTTP 5xx error threshold percentage.",
    )

    parser.add_argument(
        "--latency-threshold",
        type=float,
        default=100.0,
        help="HTTP p95 latency threshold in milliseconds.",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    args.database.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    store = SQLiteAlertStore(args.database)

    try:
        run_monitoring_loop(
            store=store,
            interval_seconds=args.interval,
            error_threshold_percent=args.error_threshold,
            latency_threshold_ms=args.latency_threshold,
        )
    except KeyboardInterrupt:
        logger.info("Monitoring interrupted by user.")


if __name__ == "__main__":
    main()
