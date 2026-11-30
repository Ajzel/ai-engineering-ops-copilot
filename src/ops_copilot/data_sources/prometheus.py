
import json
import os
from urllib.parse import urlencode
from urllib.request import urlopen


class PrometheusClient:
    """Query metrics from the Prometheus HTTP API."""

    def __init__(self, base_url: str | None = None):
        self.base_url = (
            base_url
            or os.getenv("PROMETHEUS_URL", "http://localhost:9090")
        ).rstrip("/")

    def query(self, expression: str) -> list[dict]:
        """Execute a PromQL instant query."""

        params = urlencode({"query": expression})
        url = f"{self.base_url}/api/v1/query?{params}"

        with urlopen(url, timeout=10) as response:
            payload = json.load(response)

        if payload.get("status") != "success":
            raise RuntimeError(
                f"Prometheus query failed: {payload.get('error', 'Unknown error')}"
            )

        if payload.get("data", {}).get("resultType") != "vector":
            raise ValueError("Expected a Prometheus instant-vector result")

        return payload["data"]["result"]
