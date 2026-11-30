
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
