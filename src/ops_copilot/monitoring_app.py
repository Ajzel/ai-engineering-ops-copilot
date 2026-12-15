
import asyncio
import os
import time

from fastapi import FastAPI, HTTPException, Request
from prometheus_client import Counter, Histogram, make_asgi_app

app = FastAPI(title="AI Engineering Ops Copilot Monitoring Demo")

DEMO_MODE = os.getenv("OPS_COPILOT_DEMO_MODE", "false").lower() == "true"

REQUEST_COUNT = Counter(
    "ops_copilot_http_requests_total",
    "Total HTTP requests handled by the monitoring application",
    ["method", "endpoint", "status_code"],
)

REQUEST_LATENCY = Histogram(
    "ops_copilot_http_request_duration_seconds",
    "HTTP request processing duration in seconds",
    ["method", "endpoint"],
)


@app.middleware("http")
async def record_metrics(request: Request, call_next):
    start = time.perf_counter()
    endpoint = request.url.path

    status_code = "500"

    try:
        response = await call_next(request)
        status_code = str(response.status_code)
        return response
    finally:
        duration = time.perf_counter() - start

        # Exclude Prometheus scrape requests from application metrics.
        if endpoint != "/metrics" and not endpoint.startswith("/metrics/"):
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=endpoint,
                status_code=status_code,
            ).inc()

            REQUEST_LATENCY.labels(
                method=request.method,
                endpoint=endpoint,
            ).observe(duration)


@app.get("/health")
def health():
    return {"status": "healthy"}


if DEMO_MODE:

    @app.get("/demo/error")
    async def demo_error():
        """Generate a controlled HTTP 500 response for testing."""
        raise HTTPException(
            status_code=500,
            detail="Simulated application error",
        )

    @app.get("/demo/slow")
    async def demo_slow():
        """Generate a controlled high-latency response for testing."""
        await asyncio.sleep(0.5)

        return {
            "status": "success",
            "simulated": True,
            "delay_ms": 500,
        }


app.mount("/metrics", make_asgi_app())
