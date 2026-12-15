
from ops_copilot import monitoring_runner
from ops_copilot.alert_store import SQLiteAlertStore


def make_evaluation():
    alert = {
        "alert_id": "anomaly:http_p95_latency",
        "metric": "http_p95_latency",
        "status": "firing",
        "observed_value": 150.0,
        "threshold": 100.0,
        "data_source": "prometheus",
        "is_simulated": False,
    }

    return {
        "alerts": [alert],
        "alert_count": 1,
        "error_rate_assessment": {"status": "normal"},
        "latency_assessment": {"status": "elevated"},
        "data_source": "prometheus",
        "is_simulated": False,
    }


def test_monitoring_cycle_persists_alert(tmp_path, monkeypatch):
    store = SQLiteAlertStore(tmp_path / "alerts.db")

    monkeypatch.setattr(
        monitoring_runner,
        "evaluate_application_alerts",
        lambda **kwargs: make_evaluation(),
    )

    result = monitoring_runner.run_monitoring_cycle(store)

    assert result["status"] == "success"
    assert result["data_source"] == "prometheus"
    assert result["is_simulated"] is False
    assert result["lifecycle"]["active_count"] == 1
    assert result["lifecycle"]["events"][0]["event"] == "firing"

    saved_alert = store.get_alert("anomaly:http_p95_latency")
    assert saved_alert["status"] == "firing"


def test_monitoring_cycle_does_not_persist_invalid_evaluation(
    tmp_path, monkeypatch
):
    store = SQLiteAlertStore(tmp_path / "alerts.db")

    monkeypatch.setattr(
        monitoring_runner,
        "evaluate_application_alerts",
        lambda **kwargs: {
            "error": "Invalid alert thresholds.",
            "alerts": [],
        },
    )

    result = monitoring_runner.run_monitoring_cycle(store)

    assert result["status"] == "error"
    assert result["persistence"] == "not_performed"
    assert store.get_active_alerts() == {}


def test_monitoring_cycle_rejects_missing_assessment_status(
    tmp_path, monkeypatch
):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    evaluation = make_evaluation()
    evaluation["latency_assessment"] = {}

    monkeypatch.setattr(
        monitoring_runner,
        "evaluate_application_alerts",
        lambda **kwargs: evaluation,
    )

    result = monitoring_runner.run_monitoring_cycle(store)

    assert result["status"] == "error"
    assert result["persistence"] == "not_performed"
    assert store.get_active_alerts() == {}
