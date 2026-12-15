import math
import sqlite3

import pytest

from ops_copilot.alert_store import SQLiteAlertStore


def make_alert(
    alert_id="anomaly:http_p95_latency",
    status="firing",
    value=150.0,
):
    return {
        "alert_id": alert_id,
        "metric": alert_id.removeprefix("anomaly:"),
        "status": status,
        "observed_value": value,
        "threshold": 100.0,
    }


def test_initialize_creates_alert_table(tmp_path):
    db_path = tmp_path / "alerts.db"
    store = SQLiteAlertStore(db_path)

    store.initialize()

    assert db_path.exists()

    with sqlite3.connect(db_path) as connection:
        row = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name='alerts'"
        ).fetchone()

    assert row is not None


def test_insert_and_retrieve_alert(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    store.upsert_alert(make_alert())

    saved = store.get_alert("anomaly:http_p95_latency")

    assert saved is not None
    assert saved["status"] == "firing"
    assert saved["metric"] == "http_p95_latency"
    assert saved["observed_value"] == 150.0
    assert saved["threshold"] == 100.0
    assert saved["updated_at"] is not None


def test_upsert_updates_existing_alert(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    store.upsert_alert(make_alert(value=150.0))
    store.upsert_alert(make_alert(value=200.0))

    saved = store.get_alert("anomaly:http_p95_latency")

    assert saved["observed_value"] == 200.0
    assert len(store.list_alerts()) == 1


def test_resolved_alert_is_persisted(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    store.upsert_alert(make_alert(status="firing"))
    store.upsert_alert(make_alert(status="resolved"))

    saved = store.get_alert("anomaly:http_p95_latency")

    assert saved["status"] == "resolved"


def test_unknown_alert_returns_none(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    assert store.get_alert("anomaly:unknown") is None


def test_list_alerts_returns_multiple_records(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    store.upsert_alert(
        make_alert("anomaly:http_p95_latency")
    )
    store.upsert_alert(
        make_alert("anomaly:http_5xx_error_rate")
    )

    alerts = store.list_alerts()

    assert len(alerts) == 2
    assert {
        alert["alert_id"] for alert in alerts
    } == {
        "anomaly:http_p95_latency",
        "anomaly:http_5xx_error_rate",
    }


def test_initialize_is_idempotent(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")

    store.initialize()
    store.upsert_alert(make_alert())
    store.initialize()

    assert len(store.list_alerts()) == 1


@pytest.mark.parametrize(
    "invalid_alert",
    [
        None,
        "invalid",
    ],
)
def test_invalid_alert_type_is_rejected(
    tmp_path,
    invalid_alert,
):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    with pytest.raises(
        TypeError,
        match="Alert must be a dictionary.",
    ):
        store.upsert_alert(invalid_alert)

    assert store.list_alerts() == []


@pytest.mark.parametrize(
    "invalid_alert",
    [
        {},
        {"alert_id": "", "metric": "http_p95_latency", "status": "firing"},
        {"alert_id": "wrong-id", "metric": "http_p95_latency", "status": "firing"},
        {"alert_id": "anomaly:http_p95_latency", "metric": "", "status": "firing"},
        {"alert_id": "anomaly:http_p95_latency", "metric": "http_p95_latency", "status": "invalid"},
        {"alert_id": "anomaly:http_p95_latency", "metric": "http_p95_latency"},
    ],
)
def test_invalid_alert_identity_or_status_is_rejected(
    tmp_path,
    invalid_alert,
):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    with pytest.raises(ValueError):
        store.upsert_alert(invalid_alert)

    assert store.list_alerts() == []


@pytest.mark.parametrize(
    "field,value",
    [
        ("observed_value", math.nan),
        ("observed_value", math.inf),
        ("observed_value", -math.inf),
        ("observed_value", -1.0),
        ("observed_value", True),
        ("observed_value", "150"),
        ("threshold", math.nan),
        ("threshold", math.inf),
        ("threshold", -math.inf),
        ("threshold", -1.0),
        ("threshold", True),
        ("threshold", "100"),
    ],
)
def test_invalid_numeric_values_are_rejected(
    tmp_path,
    field,
    value,
):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    alert = make_alert()
    alert[field] = value

    with pytest.raises(ValueError):
        store.upsert_alert(alert)

    assert store.list_alerts() == []


@pytest.mark.parametrize(
    "metric,threshold",
    [
        ("http_p95_latency", 0.0),
        ("http_5xx_error_rate", 101.0),
    ],
)
def test_invalid_metric_thresholds_are_rejected(
    tmp_path,
    metric,
    threshold,
):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    alert = make_alert(
        alert_id=f"anomaly:{metric}",
    )
    alert["threshold"] = threshold

    with pytest.raises(ValueError):
        store.upsert_alert(alert)

    assert store.list_alerts() == []


def test_get_active_alerts_returns_firing_records(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    store.upsert_alert(
        make_alert("anomaly:http_p95_latency")
    )
    store.upsert_alert(
        make_alert("anomaly:http_5xx_error_rate")
    )

    active = store.get_active_alerts()

    assert len(active) == 2
    assert set(active) == {
        "anomaly:http_p95_latency",
        "anomaly:http_5xx_error_rate",
    }
    assert all(
        alert["status"] == "firing"
        for alert in active.values()
    )


def test_get_active_alerts_excludes_resolved_records(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    firing = make_alert("anomaly:http_p95_latency")
    resolved = make_alert(
        "anomaly:http_5xx_error_rate",
        status="resolved",
    )

    store.upsert_alert(firing)
    store.upsert_alert(resolved)

    active = store.get_active_alerts()

    assert list(active) == ["anomaly:http_p95_latency"]

    # The resolved alert remains stored for later inspection.
    saved = store.get_alert("anomaly:http_5xx_error_rate")
    assert saved["status"] == "resolved"


def test_active_alerts_persist_across_store_instances(tmp_path):
    db_path = tmp_path / "alerts.db"

    first_store = SQLiteAlertStore(db_path)
    first_store.initialize()
    first_store.upsert_alert(make_alert(value=175.0))

    # Simulate a separate process or later execution by
    # constructing a new store connected to the same file.
    second_store = SQLiteAlertStore(db_path)

    active = second_store.get_active_alerts()

    assert len(active) == 1
    assert (
        active["anomaly:http_p95_latency"]["observed_value"]
        == 175.0
    )


def test_get_active_alerts_returns_empty_when_none_firing(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    store.upsert_alert(
        make_alert(status="resolved")
    )

    assert store.get_active_alerts() == {}


def test_record_and_retrieve_alert_event(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    store.record_event(
        "anomaly:http_p95_latency",
        "firing",
    )

    events = store.get_alert_events("anomaly:http_p95_latency")

    assert len(events) == 1
    assert events[0]["alert_id"] == "anomaly:http_p95_latency"
    assert events[0]["event_type"] == "firing"
    assert events[0]["recorded_at"] is not None


def test_alert_events_preserve_insertion_order(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    alert_id = "anomaly:http_p95_latency"

    for event_type in ("firing", "unchanged", "resolved"):
        store.record_event(alert_id, event_type)

    events = store.get_alert_events(alert_id)

    assert [event["event_type"] for event in events] == [
        "firing",
        "unchanged",
        "resolved",
    ]
    assert [event["event_id"] for event in events] == sorted(
        event["event_id"] for event in events
    )


def test_alert_events_persist_across_store_instances(tmp_path):
    db_path = tmp_path / "alerts.db"

    first_store = SQLiteAlertStore(db_path)
    first_store.initialize()
    first_store.record_event(
        "anomaly:http_p95_latency",
        "firing",
    )

    second_store = SQLiteAlertStore(db_path)
    events = second_store.get_alert_events(
        "anomaly:http_p95_latency"
    )

    assert len(events) == 1
    assert events[0]["event_type"] == "firing"


def test_alert_history_is_scoped_to_alert_id(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    store.record_event(
        "anomaly:http_p95_latency",
        "firing",
    )
    store.record_event(
        "anomaly:http_5xx_error_rate",
        "resolved",
    )

    latency_events = store.get_alert_events(
        "anomaly:http_p95_latency"
    )

    assert len(latency_events) == 1
    assert latency_events[0]["event_type"] == "firing"


@pytest.mark.parametrize(
    "alert_id,event_type",
    [
        ("", "firing"),
        (None, "firing"),
        ("anomaly:http_p95_latency", "invalid"),
        ("anomaly:http_p95_latency", None),
    ],
)
def test_invalid_alert_events_are_rejected(
    tmp_path,
    alert_id,
    event_type,
):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    with pytest.raises(ValueError):
        store.record_event(alert_id, event_type)

    assert store.get_alert_events(
        "anomaly:http_p95_latency"
    ) == []

def test_lifecycle_transaction_rolls_back_on_event_failure(
    tmp_path,
):
    db_path = tmp_path / "alerts.db"
    store = SQLiteAlertStore(db_path)
    store.initialize()

    alert_id = "anomaly:http_p95_latency"

    original = make_alert(value=150.0)
    store.upsert_alert(original)

    updated = make_alert(value=200.0)

    result = {
        "active_alerts": {
            alert_id: updated,
        },
        "events": [
            {
                "alert_id": alert_id,
                "event": "firing",
            }
        ],
    }

    # The trigger forces event insertion to fail at the
    # database level, after the state update is attempted.
    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TRIGGER reject_alert_events
            BEFORE INSERT ON alert_events
            BEGIN
                SELECT RAISE(
                    ABORT,
                    'simulated event insertion failure'
                );
            END
            """
        )

    with pytest.raises(
        sqlite3.IntegrityError,
        match="simulated event insertion failure",
    ):
        store.save_lifecycle_result(
            previous_alerts={alert_id: original},
            result=result,
        )

    # The prior state must remain unchanged.
    saved = store.get_alert(alert_id)

    assert saved["status"] == "firing"
    assert saved["observed_value"] == 150.0

    # No event should have been committed.
    assert store.get_alert_events(alert_id) == []
