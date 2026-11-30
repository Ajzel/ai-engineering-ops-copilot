
import time

from fastapi import FastAPI, Request
from prometheus_client import Counter, Histogram, make_asgi_app

app = FastAPI(title="AI Engineering Ops Copilot Monitoring Demo")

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

    response = None
    status_code = "500"

    try:
        response = await call_next(request)
        status_code = str(response.status_code)
        return response
    finally:
        duration = time.perf_counter() - start

        if endpoint != "/metrics":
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


app.mount("/metrics", make_asgi_app())
