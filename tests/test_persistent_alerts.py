
from ops_copilot.alert_store import SQLiteAlertStore
from ops_copilot.persistent_alerts import persist_alert_lifecycle


def make_alert(value=150.0):
    return {
        "alert_id": "anomaly:http_p95_latency",
        "metric": "http_p95_latency",
        "status": "firing",
        "observed_value": value,
        "threshold": 100.0,
        "data_source": "prometheus",
        "is_simulated": False,
    }


def test_new_alert_is_persisted(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    result = persist_alert_lifecycle(
        store=store,
        new_alerts=[make_alert()],
        assessment_statuses={"http_p95_latency": "elevated"},
    )

    assert result["active_count"] == 1
    assert result["events"][0]["event"] == "firing"
    assert store.get_alert("anomaly:http_p95_latency")["status"] == "firing"


def test_repeated_alert_is_deduplicated_across_store_instances(tmp_path):
    db_path = tmp_path / "alerts.db"

    first_store = SQLiteAlertStore(db_path)
    first_store.initialize()

    persist_alert_lifecycle(
        first_store,
        [make_alert(150.0)],
        {"http_p95_latency": "elevated"},
    )

    second_store = SQLiteAlertStore(db_path)

    result = persist_alert_lifecycle(
        second_store,
        [make_alert(180.0)],
        {"http_p95_latency": "elevated"},
    )

    assert result["active_count"] == 1
    assert result["events"][0]["event"] == "unchanged"
    assert second_store.get_alert(
        "anomaly:http_p95_latency"
    )["observed_value"] == 180.0
    assert len(second_store.list_alerts()) == 1


def test_normal_assessment_persists_resolution(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    persist_alert_lifecycle(
        store,
        [make_alert()],
        {"http_p95_latency": "elevated"},
    )

    result = persist_alert_lifecycle(
        store,
        [],
        {"http_p95_latency": "normal"},
    )

    assert result["active_count"] == 0
    assert result["events"][0]["event"] == "resolved"
    assert store.get_active_alerts() == {}
    assert store.get_alert(
        "anomaly:http_p95_latency"
    )["status"] == "resolved"


def test_insufficient_data_preserves_firing_alert(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    persist_alert_lifecycle(
        store,
        [make_alert()],
        {"http_p95_latency": "elevated"},
    )

    result = persist_alert_lifecycle(
        store,
        [],
        {"http_p95_latency": "insufficient_data"},
    )

    assert result["active_count"] == 1
    assert result["events"][0]["event"] == "data_unavailable"
    assert store.get_alert(
        "anomaly:http_p95_latency"
    )["status"] == "firing"


def test_resolved_alert_can_fire_again(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    persist_alert_lifecycle(
        store,
        [make_alert()],
        {"http_p95_latency": "elevated"},
    )

    persist_alert_lifecycle(
        store,
        [],
        {"http_p95_latency": "normal"},
    )

    result = persist_alert_lifecycle(
        store,
        [make_alert(200.0)],
        {"http_p95_latency": "elevated"},
    )

    assert result["active_count"] == 1
    assert result["events"][0]["event"] == "firing"
    assert store.get_alert(
        "anomaly:http_p95_latency"
    )["status"] == "firing"
    assert store.get_alert(
        "anomaly:http_p95_latency"
    )["observed_value"] == 200.0


def test_multiple_alerts_transition_independently(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    latency = make_alert(value=150.0)

    error = {
        "alert_id": "anomaly:http_5xx_error_rate",
        "metric": "http_5xx_error_rate",
        "status": "firing",
        "observed_value": 8.0,
        "threshold": 5.0,
        "data_source": "prometheus",
        "is_simulated": False,
    }

    first = persist_alert_lifecycle(
        store,
        [latency, error],
        {
            "http_p95_latency": "elevated",
            "http_5xx_error_rate": "elevated",
        },
    )

    assert first["active_count"] == 2

    # Latency recovers while HTTP errors remain elevated.
    second = persist_alert_lifecycle(
        store,
        [error],
        {
            "http_p95_latency": "normal",
            "http_5xx_error_rate": "elevated",
        },
    )

    assert second["active_count"] == 1

    active = store.get_active_alerts()

    assert set(active) == {"anomaly:http_5xx_error_rate"}

    assert store.get_alert(
        "anomaly:http_p95_latency"
    )["status"] == "resolved"

    assert store.get_alert(
        "anomaly:http_5xx_error_rate"
    )["status"] == "firing"

    events = {
        event["alert_id"]: event["event"]
        for event in second["events"]
    }

    assert events == {
        "anomaly:http_5xx_error_rate": "unchanged",
        "anomaly:http_p95_latency": "resolved",
    }

def test_full_lifecycle_event_history_is_persisted(tmp_path):
    db_path = tmp_path / "alerts.db"

    store = SQLiteAlertStore(db_path)
    store.initialize()

    alert_id = "anomaly:http_p95_latency"

    # A new elevated assessment fires the alert.
    persist_alert_lifecycle(
        store,
        [make_alert(150.0)],
        {"http_p95_latency": "elevated"},
    )

    # A repeated elevated assessment is deduplicated.
    persist_alert_lifecycle(
        SQLiteAlertStore(db_path),
        [make_alert(180.0)],
        {"http_p95_latency": "elevated"},
    )

    # Insufficient data must not resolve the alert.
    persist_alert_lifecycle(
        SQLiteAlertStore(db_path),
        [],
        {"http_p95_latency": "insufficient_data"},
    )

    # A normal assessment resolves the alert.
    persist_alert_lifecycle(
        SQLiteAlertStore(db_path),
        [],
        {"http_p95_latency": "normal"},
    )

    # The alert can fire again after recovery.
    persist_alert_lifecycle(
        SQLiteAlertStore(db_path),
        [make_alert(200.0)],
        {"http_p95_latency": "elevated"},
    )

    events = store.get_alert_events(alert_id)

    assert [event["event_type"] for event in events] == [
        "firing",
        "unchanged",
        "data_unavailable",
        "resolved",
        "firing",
    ]

    assert all(
        event["recorded_at"] is not None
        for event in events
    )

    saved = store.get_alert(alert_id)
    assert saved["status"] == "firing"
    assert saved["observed_value"] == 200.0


def test_persisted_events_are_isolated_by_alert_id(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    store.initialize()

    latency = make_alert(150.0)

    error_rate = {
        "alert_id": "anomaly:http_5xx_error_rate",
        "metric": "http_5xx_error_rate",
        "status": "firing",
        "observed_value": 8.0,
        "threshold": 5.0,
        "data_source": "prometheus",
        "is_simulated": False,
    }

    persist_alert_lifecycle(
        store,
        [latency, error_rate],
        {
            "http_p95_latency": "elevated",
            "http_5xx_error_rate": "elevated",
        },
    )

    persist_alert_lifecycle(
        store,
        [error_rate],
        {
            "http_p95_latency": "normal",
            "http_5xx_error_rate": "elevated",
        },
    )

    latency_events = store.get_alert_events(
        "anomaly:http_p95_latency"
    )
    error_events = store.get_alert_events(
        "anomaly:http_5xx_error_rate"
    )

    assert [event["event_type"] for event in latency_events] == [
        "firing",
        "resolved",
    ]

    assert [event["event_type"] for event in error_events] == [
        "firing",
        "unchanged",
    ]
