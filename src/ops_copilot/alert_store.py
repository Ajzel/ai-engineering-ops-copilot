import math
import sqlite3
from pathlib import Path
from typing import Any


class SQLiteAlertStore:
    """Persist alert lifecycle records in a local SQLite database."""

    def __init__(self, db_path: str | Path):
        self.db_path = str(db_path)

    def initialize(self) -> None:
        """Create the alert table if it does not already exist."""

        with sqlite3.connect(self.db_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS alerts (
                    alert_id TEXT PRIMARY KEY,
                    metric TEXT NOT NULL,
                    status TEXT NOT NULL,
                    observed_value REAL,
                    threshold REAL,
                    updated_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP,
                    CHECK (status IN ('firing', 'resolved'))
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS alert_events (
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    alert_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    recorded_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP,
                    CHECK (
                        event_type IN (
                            'firing',
                            'unchanged',
                            'resolved',
                            'data_unavailable'
                        )
                    )
                )
                """
            )

            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS
                    idx_alert_events_alert_id
                ON alert_events(alert_id)
                """
            )


    @staticmethod
    def validate_alert(alert: dict[str, Any]) -> None:
        """Validate an alert before writing it to SQLite."""

        if not isinstance(alert, dict):
            raise ValueError("Alert must be a dictionary.")

        alert_id = alert.get("alert_id")
        metric = alert.get("metric")
        status = alert.get("status")

        if (
            not isinstance(alert_id, str)
            or not isinstance(metric, str)
            or not metric
            or alert_id != f"anomaly:{metric}"
        ):
            raise ValueError("Invalid alert identity.")

        if status not in {"firing", "resolved"}:
            raise ValueError("Invalid alert status.")

        for field in ("observed_value", "threshold"):
            value = alert.get(field)

            if value is None:
                continue

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or value < 0
            ):
                raise ValueError(f"Invalid {field}.")

        threshold = alert.get("threshold")

        if threshold is not None:
            if metric == "http_p95_latency" and threshold <= 0:
                raise ValueError("Latency threshold must be positive.")

            if metric == "http_5xx_error_rate" and threshold > 100:
                raise ValueError("Error threshold cannot exceed 100.")

    def upsert_alert(self, alert: dict[str, Any]) -> None:
        """Insert an alert or update its existing record."""
        self.validate_alert(alert)
        with sqlite3.connect(self.db_path) as connection:
            connection.execute(
                """
                INSERT INTO alerts (
                    alert_id,
                    metric,
                    status,
                    observed_value,
                    threshold
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(alert_id) DO UPDATE SET
                    metric = excluded.metric,
                    status = excluded.status,
                    observed_value = excluded.observed_value,
                    threshold = excluded.threshold,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (
                    alert["alert_id"],
                    alert["metric"],
                    alert["status"],
                    alert.get("observed_value"),
                    alert.get("threshold"),
                ),
            )

    def get_alert(self, alert_id: str) -> dict[str, Any] | None:
        """Retrieve an alert by ID."""

        with sqlite3.connect(self.db_path) as connection:
            connection.row_factory = sqlite3.Row

            row = connection.execute(
                "SELECT * FROM alerts WHERE alert_id = ?",
                (alert_id,),
            ).fetchone()

            return dict(row) if row else None

    def list_alerts(self) -> list[dict[str, Any]]:
        """Retrieve all stored alerts."""

        with sqlite3.connect(self.db_path) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute(
                "SELECT * FROM alerts ORDER BY alert_id"
            ).fetchall()

            return [dict(row) for row in rows]

    def get_active_alerts(self) -> dict[str, dict[str, Any]]:
        """Retrieve firing alerts keyed by alert ID.

        Resolved alerts remain stored but are excluded from
        the active lifecycle state.
        """

        with sqlite3.connect(self.db_path) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute(
                """
                SELECT *
                FROM alerts
                WHERE status = ?
                ORDER BY alert_id
                """,
                ("firing",),
            ).fetchall()

            return {
                row["alert_id"]: dict(row)
                for row in rows
            }

    def record_event(
        self,
        alert_id: str,
        event_type: str,
    ) -> None:
        """Record an alert lifecycle event."""

        valid_events = {
            "firing",
            "unchanged",
            "resolved",
            "data_unavailable",
        }

        if not isinstance(alert_id, str) or not alert_id.strip():
            raise ValueError("Invalid alert ID.")

        if not isinstance(event_type, str) or event_type not in valid_events:
            raise ValueError("Invalid alert event type.")

        with sqlite3.connect(self.db_path) as connection:
            connection.execute(
                """
                INSERT INTO alert_events (
                    alert_id,
                    event_type
                )
                VALUES (?, ?)
                """,
                (alert_id, event_type),
            )

    def get_alert_events(
        self,
        alert_id: str,
    ) -> list[dict[str, Any]]:
        """Retrieve alert events in insertion order."""

        with sqlite3.connect(self.db_path) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute(
                """
                SELECT *
                FROM alert_events
                WHERE alert_id = ?
                ORDER BY event_id
                """,
                (alert_id,),
            ).fetchall()

            return [dict(row) for row in rows]


    def save_lifecycle_result(
        self,
        previous_alerts: dict[str, dict[str, Any]],
        result: dict[str, Any],
    ) -> None:
        """Atomically persist alert states and lifecycle events."""

        active_alerts = result["active_alerts"]
        events = result["events"]

        updates = list(active_alerts.values())

        for event in events:
            if event["event"] != "resolved":
                continue

            previous = previous_alerts[event["alert_id"]]
            updates.append({
                **previous,
                "status": "resolved",
            })

        # Validate everything before opening the transaction.
        for alert in updates:
            self.validate_alert(alert)

        valid_events = {
            "firing",
            "unchanged",
            "resolved",
            "data_unavailable",
        }

        for event in events:
            alert_id = event["alert_id"]
            event_type = event["event"]

            if (
                not isinstance(alert_id, str)
                or not alert_id.strip()
                or not isinstance(event_type, str)
                or event_type not in valid_events
            ):
                raise ValueError("Invalid lifecycle event.")

        with sqlite3.connect(self.db_path) as connection:
            for alert in updates:
                connection.execute(
                    """
                    INSERT INTO alerts (
                        alert_id,
                        metric,
                        status,
                        observed_value,
                        threshold
                    )
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(alert_id) DO UPDATE SET
                        metric = excluded.metric,
                        status = excluded.status,
                        observed_value = excluded.observed_value,
                        threshold = excluded.threshold,
                        updated_at = CURRENT_TIMESTAMP
                    """,
                    (
                        alert["alert_id"],
                        alert["metric"],
                        alert["status"],
                        alert.get("observed_value"),
                        alert.get("threshold"),
                    ),
                )

            for event in events:
                connection.execute(
                    """
                    INSERT INTO alert_events (
                        alert_id,
                        event_type
                    )
                    VALUES (?, ?)
                    """,
                    (
                        event["alert_id"],
                        event["event"],
                    ),
                )
