
import os
import subprocess
import sys

from fastapi.testclient import TestClient

from ops_copilot.monitoring_app import app


def test_monitoring_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_monitoring_metrics_endpoint():
    with TestClient(app) as client:
        client.get("/health")
        response = client.get("/metrics/")

    assert response.status_code == 200
    assert "ops_copilot_http_requests_total" in response.text
    assert "ops_copilot_http_request_duration_seconds" in response.text


def test_monitoring_app_records_health_requests():
    with TestClient(app) as client:
        client.get("/health")
        response = client.get("/metrics/")

    assert 'endpoint="/health"' in response.text
    assert 'status_code="200"' in response.text


def run_isolated_monitoring_test(script, demo_mode=None):
    """Run monitoring tests in an isolated Python process."""
    env = os.environ.copy()
    env.pop("OPS_COPILOT_DEMO_MODE", None)

    if demo_mode is not None:
        env["OPS_COPILOT_DEMO_MODE"] = demo_mode

    result = subprocess.run(
        [sys.executable, "-c", script],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 0, (
        f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
    )


def test_demo_mode_disabled_by_default():
    run_isolated_monitoring_test(
        """
from fastapi.testclient import TestClient
from ops_copilot.monitoring_app import app, DEMO_MODE

assert DEMO_MODE is False

with TestClient(app) as client:
    assert client.get("/demo/error").status_code == 404
    assert client.get("/demo/slow").status_code == 404
"""
    )


def test_demo_mode_explicitly_disabled():
    run_isolated_monitoring_test(
        """
from fastapi.testclient import TestClient
from ops_copilot.monitoring_app import app

with TestClient(app) as client:
    assert client.get("/demo/error").status_code == 404
    assert client.get("/demo/slow").status_code == 404
""",
        demo_mode="false",
    )


def test_demo_error_endpoint():
    run_isolated_monitoring_test(
        """
from fastapi.testclient import TestClient
from ops_copilot.monitoring_app import app

with TestClient(app) as client:
    response = client.get("/demo/error")

assert response.status_code == 500
assert response.json()["detail"] == "Simulated application error"
""",
        demo_mode="true",
    )


def test_demo_slow_endpoint():
    run_isolated_monitoring_test(
        """
import time

from fastapi.testclient import TestClient
from ops_copilot.monitoring_app import app

with TestClient(app) as client:
    start = time.perf_counter()
    response = client.get("/demo/slow")
    elapsed = time.perf_counter() - start

assert response.status_code == 200
assert response.json()["simulated"] is True
assert response.json()["delay_ms"] == 500
assert elapsed >= 0.5
""",
        demo_mode="true",
    )


def test_metrics_scrapes_are_excluded():
    run_isolated_monitoring_test(
        """
from fastapi.testclient import TestClient
from ops_copilot.monitoring_app import app

with TestClient(app) as client:
    client.get("/health")
    client.get("/metrics")
    client.get("/metrics/")
    client.get("/metrics/unknown")
    response = client.get("/metrics/")

assert response.status_code == 200

for line in response.text.splitlines():
    if line.startswith("ops_copilot_http_"):
        assert 'endpoint="/metrics' not in line

assert 'endpoint="/health"' in response.text
"""
    )


def test_demo_requests_are_recorded_in_metrics():
    run_isolated_monitoring_test(
        """
from fastapi.testclient import TestClient
from ops_copilot.monitoring_app import app
from prometheus_client import REGISTRY

with TestClient(app) as client:
    client.get("/demo/error")
    client.get("/demo/slow")

error_count = REGISTRY.get_sample_value(
    "ops_copilot_http_requests_total",
    {
        "method": "GET",
        "endpoint": "/demo/error",
        "status_code": "500",
    },
)

slow_count = REGISTRY.get_sample_value(
    "ops_copilot_http_request_duration_seconds_count",
    {
        "method": "GET",
        "endpoint": "/demo/slow",
    },
)

slow_duration = REGISTRY.get_sample_value(
    "ops_copilot_http_request_duration_seconds_sum",
    {
        "method": "GET",
        "endpoint": "/demo/slow",
    },
)

assert error_count == 1
assert slow_count == 1
assert slow_duration >= 0.5
""",
        demo_mode="true",
    )
