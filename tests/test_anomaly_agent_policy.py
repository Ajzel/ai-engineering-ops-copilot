
from ops_copilot.agent import INVESTIGATION_POLICY


def test_policy_recommends_anomaly_tool():
    assert "assess_application_anomalies" in INVESTIGATION_POLICY
    assert "prefer" in INVESTIGATION_POLICY


def test_policy_identifies_development_thresholds():
    assert "5% HTTP 5xx errors" in INVESTIGATION_POLICY
    assert "100 ms" in INVESTIGATION_POLICY
    assert "illustrative development thresholds" in INVESTIGATION_POLICY


def test_policy_handles_insufficient_data():
    assert "insufficient_data" in INVESTIGATION_POLICY
    assert "Never interpret missing 5xx metrics" in INVESTIGATION_POLICY


def test_policy_separates_real_and_synthetic_evidence():
    assert "real Prometheus monitoring observations" in INVESTIGATION_POLICY
    assert "synthetic incidents" in INVESTIGATION_POLICY


def test_policy_avoids_unconfirmed_causation():
    assert "threshold violation establishes" in INVESTIGATION_POLICY
    assert "incident causation" in INVESTIGATION_POLICY


def test_policy_preserves_raw_prometheus_queries():
    assert "query_prometheus_metrics" in INVESTIGATION_POLICY
    assert "raw metrics" in INVESTIGATION_POLICY
