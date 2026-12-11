
from typing import Any

from ops_copilot.alert_lifecycle import reconcile_alerts
from ops_copilot.alert_store import SQLiteAlertStore


def persist_alert_lifecycle(
    store: SQLiteAlertStore,
    new_alerts: list[dict[str, Any]],
    assessment_statuses: dict[str, str],
) -> dict[str, Any]:
    """Reconcile and atomically persist alert lifecycle state.

    Alert states and lifecycle events are saved together.
    This function does not query Prometheus, create incidents,
    or send notifications.
    """

    previous_alerts = store.get_active_alerts()

    result = reconcile_alerts(
        active_alerts=previous_alerts,
        new_alerts=new_alerts,
        assessment_statuses=assessment_statuses,
    )

    store.save_lifecycle_result(
        previous_alerts=previous_alerts,
        result=result,
    )

    return {
        **result,
        "persistence": "sqlite",
        "is_simulated": False,
    }
