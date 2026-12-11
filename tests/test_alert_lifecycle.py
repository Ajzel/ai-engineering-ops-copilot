
import pytest

from ops_copilot.alert_lifecycle import reconcile_alerts


def make_alert(metric="http_p95_latency", value=150.0):
    return {
        "alert_id": f"anomaly:{metric}",
        "metric": metric,
        "status": "firing",
        "observed_value": value,
        "threshold": 100.0,
        "data_source": "prometheus",
        "is_simulated": False,
    }


def test_new_elevated_alert_starts_firing():
    alert = make_alert()

    result = reconcile_alerts(
        active_alerts={},
        new_alerts=[alert],
        assessment_statuses={"http_p95_latency": "elevated"},
    )

    assert result["active_count"] == 1
    assert result["events"] == [
        {
            "alert_id": alert["alert_id"],
            "event": "firing",
        }
    ]
    assert alert["alert_id"] in result["active_alerts"]


def test_repeated_alert_is_deduplicated():
    previous = make_alert(value=150.0)
    current = make_alert(value=180.0)

    result = reconcile_alerts(
        active_alerts={previous["alert_id"]: previous},
        new_alerts=[current],
        assessment_statuses={"http_p95_latency": "elevated"},
    )

    assert result["active_count"] == 1
    assert result["events"][0]["event"] == "unchanged"
    assert (
        result["active_alerts"][current["alert_id"]]["observed_value"]
        == 180.0
    )


def test_normal_assessment_resolves_alert():
    alert = make_alert()

    result = reconcile_alerts(
        active_alerts={alert["alert_id"]: alert},
        new_alerts=[],
        assessment_statuses={"http_p95_latency": "normal"},
    )

    assert result["active_count"] == 0
    assert result["active_alerts"] == {}
    assert result["events"][0]["event"] == "resolved"


def test_insufficient_data_preserves_active_alert():
    alert = make_alert()

    result = reconcile_alerts(
        active_alerts={alert["alert_id"]: alert},
        new_alerts=[],
        assessment_statuses={
            "http_p95_latency": "insufficient_data"
        },
    )

    assert result["active_count"] == 1
    assert result["events"][0]["event"] == "data_unavailable"
    assert alert["alert_id"] in result["active_alerts"]


def test_missing_assessment_does_not_resolve_alert():
    alert = make_alert()

    result = reconcile_alerts(
        active_alerts={alert["alert_id"]: alert},
        new_alerts=[],
        assessment_statuses={},
    )

    assert result["active_count"] == 1
    assert result["events"] == []


def test_multiple_alerts_are_reconciled_independently():
    error = make_alert("http_5xx_error_rate", value=8.0)
    latency = make_alert("http_p95_latency", value=150.0)

    result = reconcile_alerts(
        active_alerts={
            error["alert_id"]: error,
            latency["alert_id"]: latency,
        },
        new_alerts=[],
        assessment_statuses={
            "http_5xx_error_rate": "normal",
            "http_p95_latency": "insufficient_data",
        },
    )

    assert result["active_count"] == 1
    assert latency["alert_id"] in result["active_alerts"]
    assert error["alert_id"] not in result["active_alerts"]

    events = {event["event"] for event in result["events"]}
    assert events == {"resolved", "data_unavailable"}


def test_reconciliation_does_not_mutate_previous_state():
    alert = make_alert()
    original = {alert["alert_id"]: alert.copy()}

    reconcile_alerts(
        active_alerts=original,
        new_alerts=[make_alert(value=200.0)],
        assessment_statuses={"http_p95_latency": "elevated"},
    )

    assert original[alert["alert_id"]]["observed_value"] == 150.0


@pytest.mark.parametrize(
    "assessment_status",
    ["normal", "insufficient_data"],
)
def test_no_active_alert_remains_inactive(assessment_status):
    result = reconcile_alerts(
        active_alerts={},
        new_alerts=[],
        assessment_statuses={
            "http_p95_latency": assessment_status
        },
    )

    assert result["active_count"] == 0
    assert result["events"] == []


@pytest.mark.parametrize(
    "invalid_alert",
    [
        None,
        "invalid",
        {},
        {"alert_id": ""},
        {"alert_id": 123, "metric": "http_p95_latency", "status": "firing"},
        {"alert_id": "anomaly:http_p95_latency", "metric": None, "status": "firing"},
        {"alert_id": "wrong-id", "metric": "http_p95_latency", "status": "firing"},
        {"alert_id": "anomaly:http_p95_latency", "metric": "http_p95_latency", "status": "normal"},
    ],
)
def test_invalid_alert_candidates_are_ignored(invalid_alert):
    result = reconcile_alerts(
        active_alerts={},
        new_alerts=[invalid_alert],
        assessment_statuses={"http_p95_latency": "elevated"},
    )

    assert result["active_alerts"] == {}
    assert result["events"] == []
    assert result["active_count"] == 0


def test_candidate_without_elevated_assessment_is_ignored():
    alert = make_alert()

    result = reconcile_alerts(
        active_alerts={},
        new_alerts=[alert],
        assessment_statuses={"http_p95_latency": "normal"},
    )

    assert result["active_count"] == 0
    assert result["events"] == []


def test_candidate_with_missing_assessment_is_ignored():
    result = reconcile_alerts(
        active_alerts={},
        new_alerts=[make_alert()],
        assessment_statuses={},
    )

    assert result["active_count"] == 0
    assert result["events"] == []


def test_invalid_candidate_does_not_resolve_existing_alert():
    existing = make_alert(value=150.0)

    malformed = {
        "alert_id": existing["alert_id"],
        "metric": "http_p95_latency",
        "status": "invalid",
    }

    result = reconcile_alerts(
        active_alerts={existing["alert_id"]: existing},
        new_alerts=[malformed],
        assessment_statuses={"http_p95_latency": "normal"},
    )

    assert result["active_count"] == 1
    assert existing["alert_id"] in result["active_alerts"]
    assert not any(
        event["event"] == "resolved"
        for event in result["events"]
    )


def test_alert_resolves_after_previous_invalid_candidate():
    existing = make_alert(value=150.0)

    first = reconcile_alerts(
        active_alerts={existing["alert_id"]: existing},
        new_alerts=[
            {
                "alert_id": existing["alert_id"],
                "metric": "http_p95_latency",
                "status": "invalid",
            }
        ],
        assessment_statuses={"http_p95_latency": "normal"},
    )

    assert first["active_count"] == 1
    assert existing["alert_id"] in first["active_alerts"]

    second = reconcile_alerts(
        active_alerts=first["active_alerts"],
        new_alerts=[],
        assessment_statuses={"http_p95_latency": "normal"},
    )

    assert second["active_count"] == 0
    assert second["active_alerts"] == {}
    assert second["events"] == [
        {
            "alert_id": existing["alert_id"],
            "event": "resolved",
        }
    ]
