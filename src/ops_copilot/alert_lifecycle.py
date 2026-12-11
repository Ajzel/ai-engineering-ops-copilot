
from typing import Any


def reconcile_alerts(
    active_alerts: dict[str, dict[str, Any]],
    new_alerts: list[dict[str, Any]],
    assessment_statuses: dict[str, str],
) -> dict[str, Any]:
    """Reconcile alert candidates with in-memory active alerts.

    Does not persist state, poll Prometheus, or send notifications.
    """

    updated = {
        alert_id: alert.copy()
        for alert_id, alert in active_alerts.items()
    }
    events = []
    current_ids = set ()
    blocked_resolution_ids = set()

    for alert in new_alerts:
        if not isinstance(alert, dict):
            continue

        alert_id = alert.get("alert_id")
        metric = alert.get("metric")

        if (
            not isinstance(alert_id, str)
            or not alert_id
            or not isinstance(metric, str)
            or not metric
            or alert_id != f"anomaly:{metric}"
            or alert.get("status") != "firing"
            or assessment_statuses.get(metric) != "elevated"
        ):
            if isinstance(alert_id, str) and alert_id in updated:
                blocked_resolution_ids.add(alert_id)
            continue


        current_ids.add(alert_id)
        if alert_id in updated:
            updated[alert_id] = alert.copy()
            events.append({
                "alert_id": alert_id,
                "event": "unchanged",
            })
        else:
            updated[alert_id] = alert.copy()
            events.append({
                "alert_id": alert_id,
                "event": "firing",
            })


    for alert_id in list(updated):
        if alert_id in current_ids or alert_id in blocked_resolution_ids:
            continue

        metric = updated[alert_id]["metric"]
        status = assessment_statuses.get(metric)

        if status == "normal":
            del updated[alert_id]
            events.append({
                "alert_id": alert_id,
                "event": "resolved",
            })

        elif status == "insufficient_data":
            events.append({
                "alert_id": alert_id,
                "event": "data_unavailable",
            })

    return {
        "active_alerts": updated,
        "events": events,
        "active_count": len(updated),
    }
