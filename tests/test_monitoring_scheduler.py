import threading

import pytest

from ops_copilot import monitoring_scheduler
from ops_copilot.alert_store import SQLiteAlertStore


def test_scheduler_runs_monitoring_cycle_and_stops(
    tmp_path, monkeypatch
):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    stop_event = threading.Event()
    calls = []

    def fake_monitoring_cycle(**kwargs):
        calls.append(kwargs)
        stop_event.set()
        return {
            "status": "success",
            "lifecycle": {"active_count": 1},
        }

    monkeypatch.setattr(
        monitoring_scheduler,
        "run_monitoring_cycle",
        fake_monitoring_cycle,
    )

    monitoring_scheduler.run_monitoring_loop(
        store=store,
        interval_seconds=0.01,
        stop_event=stop_event,
    )

    assert len(calls) == 1
    assert calls[0]["store"] is store


def test_scheduler_rejects_invalid_interval(tmp_path):
    store = SQLiteAlertStore(tmp_path / "alerts.db")

    with pytest.raises(ValueError):
        monitoring_scheduler.run_monitoring_loop(
            store=store,
            interval_seconds=0,
        )


def test_scheduler_continues_after_cycle_failure(
    tmp_path, monkeypatch, caplog
):
    store = SQLiteAlertStore(tmp_path / "alerts.db")
    stop_event = threading.Event()
    calls = []

    def recovering_monitoring_cycle(**kwargs):
        calls.append(kwargs)

        if len(calls) == 1:
            raise RuntimeError("Simulated monitoring failure")

        stop_event.set()

        return {
            "status": "success",
            "lifecycle": {"active_count": 0},
        }

    monkeypatch.setattr(
        monitoring_scheduler,
        "run_monitoring_cycle",
        recovering_monitoring_cycle,
    )

    monitoring_scheduler.run_monitoring_loop(
        store=store,
        interval_seconds=0.01,
        stop_event=stop_event,
    )

    assert len(calls) == 2
    assert all(call["store"] is store for call in calls)
    assert "Monitoring cycle failed." in caplog.text
    assert stop_event.is_set()