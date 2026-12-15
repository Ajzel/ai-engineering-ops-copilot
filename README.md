
# AI Engineering Operations Copilot

**An Agentic AI-powered engineering operations platform for intelligent incident investigation, real-time observability, automated anomaly detection, and persistent alert lifecycle management.**

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![MCP](https://img.shields.io/badge/Protocol-MCP-purple)](https://modelcontextprotocol.io/)
[![LangChain](https://img.shields.io/badge/Framework-LangChain-green)](https://www.langchain.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Prometheus](https://img.shields.io/badge/Prometheus-Monitoring-E6522C?logo=prometheus)](https://prometheus.io/)
[![SQLite](https://img.shields.io/badge/SQLite-Persistence-003B57?logo=sqlite)](https://www.sqlite.org/)
[![Docker](https://img.shields.io/badge/Docker-Infrastructure-2496ED?logo=docker)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/Tests-302%20Passed-brightgreen)](#testing-and-code-quality)
[![Ruff](https://img.shields.io/badge/Ruff-All%20Checks%20Passed-brightgreen)](#testing-and-code-quality)
[![MCP Tools](https://img.shields.io/badge/MCP%20Tools-12-blueviolet)](#mcp-tools)
[![LLM Providers](https://img.shields.io/badge/LLM%20Provider%20Configurations-3-orange)](#multi-provider-llm-architecture)
[![Progress](https://img.shields.io/badge/Development-87.5%25-success)](#development-roadmap)

---

## Overview

AI Engineering Operations Copilot is an Agentic AI system designed to assist software engineers, Site Reliability Engineers (SREs), DevOps teams, and AI infrastructure engineers in investigating operational incidents and monitoring application health.

The platform combines Model Context Protocol (MCP), large language models, structured operational data, real Prometheus telemetry, and persistent alert management into a unified engineering investigation workflow.

Instead of manually examining multiple operational systems, engineers can use natural-language queries to retrieve evidence, identify anomalies, correlate deployment changes, and generate structured investigation reports.

An independent monitoring scheduler continuously evaluates application metrics and maintains alert lifecycle state without requiring an active LLM session.

> **Development status:** Phase 14 of 16 completed. The backend, MCP agent, provider fallback, Prometheus integration, anomaly detection, SQLite persistence, and automated monitoring have been implemented and validated locally. Dashboard development and final deployment remain pending.

---

## Engineering Highlights

| Metric | Verified Result |
|---|---:|
| Integrated MCP tools | 12 |
| Configured LLM provider entries | 3 |
| Healthy Prometheus scrape targets | 2 |
| Prometheus scrape interval | 15 seconds |
| Automated anomaly evaluators | 2 |
| Passing regression tests | 302 |
| Test suite growth from 91-test baseline | 231.9% |
| Regression test pass rate | 100% |
| Ruff lint violations | 0 |
| Controlled anomaly-generation requests | 120 |
| Healthy recovery requests | 360 |
| Recorded alert lifecycle events during validation | 52 |
| Successfully resolved test alerts | 2 |
| Development phases completed | 14/16 |

These results reflect verified development and controlled integration testing, not production-scale performance benchmarks.

---

## Problem Statement

Modern engineering environments generate operational information across multiple systems, including application logs, metrics, traces, incident records, and deployment histories.

Investigating an incident often requires engineers to manually correlate these sources while distinguishing actual root causes from coincidental events.

This project addresses several engineering challenges:

- Fragmented operational evidence.
- Manual incident investigation workflows.
- Delayed detection of application anomalies.
- LLM provider outages and rate limits.
- Loss of alert state across application restarts.
- Unsupported AI-generated root cause conclusions.
- Missing or insufficient observability data.

The objective is to build a reliable, extensible engineering assistant that combines AI reasoning with deterministic monitoring and evidence-based investigation.

---

## Key Features

### Agentic AI and MCP

- Natural-language incident investigation.
- Twelve reusable MCP tools.
- Dynamic tool discovery and execution.
- Structured operational evidence retrieval.
- Incident, log, trace, metric, and deployment correlation.
- Evidence-grounded investigation reports.
- Separation of confirmed observations, hypotheses, and unknowns.

### Multi-Provider LLM Resilience

- Three configurable LLM provider entries across Groq and OpenRouter.
- Sequential automatic provider fallback.
- Rate-limit and timeout handling.
- Retryable and non-retryable error classification.
- Configurable model generation limits.
- Provider connectivity diagnostics.
- Configured API key redaction in diagnostic errors.
- MCP session cleanup.

### Real-Time Observability

- FastAPI application instrumentation.
- Prometheus integration.
- HTTP request counters.
- HTTP request duration histograms.
- HTTP 5xx error-rate analysis.
- Average and p95 latency analysis.
- Natural-language PromQL investigation.
- Explicit handling of missing or invalid telemetry.

### Automated Anomaly Detection

- Configurable HTTP error-rate thresholds.
- Configurable p95 latency thresholds.
- Five-minute rolling metric evaluation windows.
- Normal, elevated, and insufficient-data assessment states.
- Safeguards against invalid measurements and zero-traffic conditions.
- Deterministic anomaly evaluation independent of LLM reasoning.

### Persistent Alert Management

- SQLite-backed alert storage.
- Persistent alert state across process restarts.
- Active and resolved alert retrieval.
- Alert lifecycle event history.
- Automatic resolution when healthy telemetry is observed.
- Preservation of existing alert state when telemetry is unavailable.
- Transactional lifecycle persistence.

### Automated Monitoring

- Independently executable monitoring scheduler.
- Configurable monitoring intervals.
- Continuous application metric evaluation.
- Automatic alert lifecycle updates.
- Recovery from unexpected monitoring-cycle failures.
- Graceful shutdown.
- Controlled error and latency simulation for local validation.

---

## System Architecture

```mermaid
flowchart TD
    U[Engineer / SRE / DevOps User] --> A[AI Operations Copilot]

    A --> B[LangChain Agent]
    B --> R[LLM Provider Router]

    R --> G[Groq GPT-OSS]
    R --> D[OpenRouter DeepSeek]
    R --> Z[OpenRouter GLM]

    B --> C[MCP Client]
    C --> M[FastMCP Server - 12 Tools]

    M --> I[Incident Investigation]
    M --> L[Application Logs]
    M --> T[Distributed Traces]
    M --> H[Deployment History]
    M --> P[Prometheus Queries]
    M --> N[Anomaly and Alert Evaluation]

    I --> S[Synthetic Operational Dataset]
    L --> S
    T --> S
    H --> S

    F[Instrumented FastAPI Application] --> E[Metrics Endpoint]
    E --> PR[Prometheus]

    P --> PR
    N --> PR

    SC[Independent Monitoring Scheduler] --> MR[Monitoring Runner]
    MR --> N
    MR --> AL[Alert Lifecycle Management]
    AL --> DB[(SQLite Alert Store)]

    B --> O[Evidence-Based Investigation Report]
    O --> U
```

The architecture separates LLM-driven investigation from deterministic monitoring.

The monitoring scheduler does not require an LLM API call to evaluate application anomalies or persist alert lifecycle changes.

---

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| Package and dependency management | uv |
| AI agent framework | LangChain |
| Agent-to-tool communication | Model Context Protocol |
| MCP server | FastMCP |
| MCP client | mcp-use |
| Primary LLM platform | Groq |
| Secondary LLM platform | OpenRouter |
| Application framework | FastAPI |
| ASGI server | Uvicorn |
| Monitoring infrastructure | Prometheus |
| Metrics instrumentation | prometheus-client |
| Persistent storage | SQLite |
| Monitoring orchestration | Python threading |
| Infrastructure containerisation | Docker |
| Automated testing | pytest |
| Static code analysis | Ruff |
| Environment configuration | python-dotenv |
| Version control | Git and GitHub |

---

## MCP Tools

The system exposes 12 operational tools through its MCP server.

| Tool | Purpose |
|---|---|
| `list_incidents` | Retrieve incidents using severity, status, and result-limit filters. |
| `get_incident_details` | Retrieve incident information and associated application logs. |
| `search_application_logs` | Search application logs using query, service, and severity filters. |
| `analyze_error_patterns` | Identify recurring application error patterns. |
| `get_service_metrics` | Retrieve service-level performance metrics. |
| `get_trace_details` | Retrieve distributed trace and span information. |
| `analyze_incident_tool` | Perform structured incident evidence analysis. |
| `get_deployment_history` | Retrieve service deployment records. |
| `correlate_incident_changes` | Examine relationships between incidents and deployment changes. |
| `query_prometheus_metrics` | Execute PromQL queries against the configured Prometheus instance. |
| `assess_application_anomalies` | Evaluate HTTP error-rate and p95 latency anomalies. |
| `evaluate_application_alerts_tool` | Evaluate application alert conditions and lifecycle transitions. |

The tools enable the agent to gather operational evidence before generating investigation conclusions.

---

## Multi-Provider LLM Architecture

The platform implements a sequential provider fallback mechanism to improve resilience against upstream model failures.

### Configured Providers

| Priority | Configuration | Model |
|---|---|---|
| 1 | Groq | `openai/gpt-oss-120b` |
| 2 | OpenRouter DeepSeek | `deepseek/deepseek-v4.1-flash` |
| 3 | OpenRouter GLM | `z-ai/glm-5.3-flash` |

All three provider configurations passed live connectivity validation during Phase 14.

### Provider Fallback Workflow

```mermaid
flowchart TD
    A[Investigation Request] --> B[Groq]

    B --> C{Successful?}
    C -->|Yes| R[Return Investigation]
    C -->|Retryable Failure| D[OpenRouter DeepSeek]
    C -->|Non-retryable Failure| X[Report Error]

    D --> E{Successful?}
    E -->|Yes| R
    E -->|Retryable Failure| F[OpenRouter GLM]
    E -->|Non-retryable Failure| X

    F --> G{Successful?}
    G -->|Yes| R
    G -->|No| X
```

Supported retryable failure categories include:

- HTTP 429 rate limits.
- HTTP 402 payment or insufficient-credit errors.
- HTTP 500, 502, 503, and 504 errors.
- Connection failures.
- Request timeouts.

Invalid requests and other non-retryable failures are not automatically retried across providers.

Provider fallback improves resilience but does not guarantee uninterrupted availability. Multiple API keys may share provider quotas, account credits, or upstream infrastructure.

---

## Prometheus Observability

The FastAPI monitoring application exposes application metrics through a dedicated Prometheus-compatible endpoint.

### Monitoring Endpoints

| Endpoint | Purpose |
|---|---|
| `/health` | Application health verification. |
| `/metrics/` | Prometheus metrics exposition. |
| `/demo/error` | Controlled HTTP 500 error generation. |
| `/demo/slow` | Controlled 500 ms response delay. |

Demo endpoints are disabled by default and must be explicitly enabled through an environment variable.

### Application Metrics

| Metric | Type |
|---|---|
| `ops_copilot_http_requests_total` | Counter |
| `ops_copilot_http_request_duration_seconds` | Histogram |

The application excludes Prometheus metrics-scrape requests from application request instrumentation to avoid contaminating application traffic measurements.

### Verified Scrape Targets

| Target | Validation Result |
|---|---|
| FastAPI application metrics | UP |
| Prometheus self-monitoring | UP |

Both targets were verified during local integration testing.

### Example PromQL Queries

#### HTTP Request Rate

```promql
sum(
    rate(
        ops_copilot_http_requests_total{
            job="ops-copilot-monitoring"
        }[5m]
    )
)
```

#### HTTP 5xx Error Rate

```promql
100 *
sum(
    rate(
        ops_copilot_http_requests_total{
            job="ops-copilot-monitoring",
            status_code=~"5.."
        }[5m]
    )
)
/
sum(
    rate(
        ops_copilot_http_requests_total{
            job="ops-copilot-monitoring"
        }[5m]
    )
)
```

#### HTTP p95 Latency

```promql
1000 *
histogram_quantile(
    0.95,
    sum by (le) (
        rate(
            ops_copilot_http_request_duration_seconds_bucket{
                job="ops-copilot-monitoring"
            }[5m]
        )
    )
)
```

The application-level anomaly evaluator additionally validates returned measurements and handles insufficient data before producing an assessment.

---

## Automated Anomaly Detection

The system evaluates two application-level anomalies using configurable thresholds.

| Anomaly | Default Threshold |
|---|---:|
| HTTP 5xx error rate | 5% |
| HTTP p95 latency | 100 ms |

### Assessment States

| State | Meaning |
|---|---|
| `normal` | Available telemetry does not exceed the configured threshold. |
| `elevated` | Available telemetry exceeds the configured threshold. |
| `insufficient_data` | Available telemetry cannot support a reliable assessment. |

The evaluation logic handles:

- Missing Prometheus time series.
- Empty query responses.
- Invalid or non-finite measurements.
- Zero application traffic.
- Invalid threshold values.
- Prometheus connection and query failures.

Missing data is not automatically interpreted as healthy application behaviour.

---

## Persistent Alert Lifecycle Management

The alert management subsystem uses SQLite to maintain durable alert state and lifecycle history.

### Alert Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Evaluation

    Evaluation --> Firing: Threshold exceeded
    Evaluation --> NoActiveAlert: Healthy telemetry
    Evaluation --> DataUnavailable: Insufficient data

    Firing --> Firing: Anomaly persists
    Firing --> Resolved: Healthy telemetry
    Firing --> DataUnavailable: Telemetry unavailable

    DataUnavailable --> Evaluation: Re-evaluate
    Resolved --> Evaluation: Next monitoring cycle
    NoActiveAlert --> Evaluation: Next monitoring cycle

    note right of DataUnavailable
        Existing alert state is preserved.
        Missing data does not resolve alerts.
    end note
```

### Alert Lifecycle Event Types

| Event | Description |
|---|---|
| `firing` | An alert becomes active. |
| `unchanged` | An existing active alert remains active. |
| `resolved` | An active alert resolves after healthy telemetry is observed. |
| `data_unavailable` | Available telemetry is insufficient for reliable evaluation. |

### SQLite Schema

#### `alerts`

| Column | Type |
|---|---|
| `alert_id` | TEXT PRIMARY KEY |
| `metric` | TEXT |
| `status` | TEXT |
| `observed_value` | REAL |
| `threshold` | REAL |
| `updated_at` | TEXT |

#### `alert_events`

| Column | Type |
|---|---|
| `event_id` | INTEGER PRIMARY KEY |
| `alert_id` | TEXT |
| `event_type` | TEXT |
| `recorded_at` | TEXT |

### Persistence Guarantees

- Alert records survive monitoring-process restarts.
- Alert lifecycle events are recorded in SQLite.
- Existing alerts are not automatically resolved when data is unavailable.
- Alert lifecycle changes are persisted transactionally.
- Historical triggering values remain available after alert resolution.

A resolved alert's stored observed value represents its historical triggering measurement and should not be interpreted as a current live metric.

---

## Automated Monitoring Scheduler

Phase 14 introduces an independently executable monitoring subsystem.

### Monitoring Components

| Module | Responsibility |
|---|---|
| `monitoring_app.py` | FastAPI instrumentation and controlled demo endpoints. |
| `monitoring_runner.py` | Executes a monitoring evaluation and persists alert lifecycle changes. |
| `monitoring_scheduler.py` | Repeatedly executes monitoring cycles and handles unexpected failures. |
| `monitoring_cli.py` | Configures and launches the monitoring scheduler. |
| `prometheus_anomaly.py` | Retrieves and evaluates Prometheus measurements. |
| `alert_service.py` | Coordinates alert evaluation and lifecycle processing. |
| `alert_store.py` | Implements persistent SQLite alert storage. |

### Monitoring Workflow

```mermaid
flowchart TD
    A[Start Monitoring CLI] --> B[Initialise SQLite Store]
    B --> C[Execute Monitoring Cycle]

    C --> D[Query Prometheus]
    D --> E[Evaluate Error Rate and p95 Latency]
    E --> F[Evaluate Alert Conditions]
    F --> G[Persist Alert Lifecycle]
    G --> H[Log Monitoring Result]

    C -->|Unexpected Failure| I[Log Failure]
    I --> J[Wait Configured Interval]
    H --> J

    J --> K{Stop Requested?}
    K -->|No| C
    K -->|Yes| L[Graceful Shutdown]
```

### Scheduler Characteristics

- Default monitoring interval: 30 seconds.
- Default database: `data/alerts.db`.
- Default HTTP error threshold: 5%.
- Default p95 latency threshold: 100 ms.
- Monitoring-cycle exceptions are logged without permanently terminating the loop.
- Shutdown is supported through Ctrl+C.
- Monitoring operates independently of the interactive MCP agent.

The scheduler waits for the configured interval after completing each cycle. Actual start-to-start timing therefore includes the monitoring execution time.

---

## Live Integration Validation

The monitoring subsystem was validated against an instrumented local FastAPI application and a running Prometheus instance.

### Controlled Anomaly Generation

The following test workload was generated:

| Workload | Requests |
|---|---:|
| Intentional HTTP 500 responses | 60 |
| Intentional slow responses | 60 |
| Total controlled anomaly requests | 120 |
| Subsequent healthy recovery requests | 360 |

The monitoring system successfully detected both configured anomaly types.

### Observed Anomalies

| Metric | Observed Value | Threshold | Initial Result |
|---|---:|---:|---|
| HTTP 5xx error rate | 33.3333% | 5% | Firing |
| HTTP p95 latency | 697.5 ms | 100 ms | Firing |

These measurements were obtained from real Prometheus instrumentation during controlled development traffic generation.

The error rate reflects the rolling Prometheus measurement window, not simply the ratio of intentionally generated error requests.

The p95 latency is a histogram-derived estimate rather than a direct measurement of an individual request.

### Alert Persistence and Recovery

The following lifecycle behaviour was verified:

1. Both anomalies were detected.
2. Both alerts entered the firing state.
3. Alert records were persisted to SQLite.
4. The monitoring scheduler was stopped and restarted.
5. Both active alerts remained available after restart.
6. Healthy application traffic was generated.
7. Both alerts automatically resolved.
8. Historical lifecycle events remained available.

### Recorded Lifecycle Events

| Event | HTTP Error Rate | HTTP p95 Latency | Total |
|---|---:|---:|---:|
| Firing | 1 | 1 | 2 |
| Unchanged | 10 | 9 | 19 |
| Data unavailable | 14 | 15 | 29 |
| Resolved | 1 | 1 | 2 |
| Total | 26 | 26 | 52 |

### Monitoring Reliability

- 25 consecutive successful monitoring cycles observed during one validation run.
- Both alerts detected and persisted successfully.
- Both alerts preserved across scheduler restart.
- Both alerts automatically resolved after healthy traffic.
- Scheduler recovery from a simulated unexpected exception verified through automated testing.
- Graceful shutdown verified with exit code 0.

> These results demonstrate functional monitoring and alert lifecycle reliability in a controlled local environment. They do not establish production availability, scalability, or service-level guarantees.

---

## Evidence-Based AI Investigation

The AI agent follows an investigation policy that separates evidence from inference.

### Investigation Categories

| Category | Description |
|---|---|
| Confirmed observations | Information directly retrieved from available operational tools. |
| Hypotheses | Plausible explanations supported by evidence but not established as fact. |
| Unknowns | Information that cannot be verified using the available data. |
| Recommendations | Suggested investigation or mitigation steps based on available evidence. |

### Investigation Principles

- Retrieve operational evidence before forming conclusions.
- Avoid fabricated logs, traces, metrics, or deployment records.
- Do not treat temporal correlation as proof of causation.
- Explicitly identify missing information.
- Distinguish synthetic operational records from measured telemetry.
- Do not claim a root cause without sufficient supporting evidence.
- Avoid automatically executing remediation actions.

### Data Provenance

| Data Source | Classification |
|---|---|
| Incident records | Synthetic development data |
| Application log records | Synthetic development data |
| Distributed trace records | Synthetic development data |
| Deployment history | Synthetic development data |
| Seeded service metrics | Synthetic development data |
| Prometheus application telemetry | Real local measurements |
| Controlled demo workload | Intentionally generated development traffic |
| SQLite alert records | Persisted monitoring evaluation results |

Real local telemetry is not equivalent to live production traffic.

---

## Example Investigation Queries

### Incident Investigation

```text
Investigate INC-002.

Retrieve incident details, application logs, service metrics,
distributed traces, and deployment history.

Separate confirmed observations, hypotheses, and unknowns.

Identify the source and provenance of each observation.

Recommend additional investigation steps without claiming
an unverified root cause.
```

### Prometheus Analysis

```text
Analyse the current application HTTP request rate,
5xx error rate, and p95 response latency.

Use Prometheus telemetry and identify any missing
or insufficient measurements.

Clearly distinguish measured values from assumptions.
```

### Anomaly Detection

```text
Assess the application for elevated HTTP error rates
and p95 latency.

Use an error-rate threshold of 5 percent and a latency
threshold of 100 milliseconds.

Report the observed values, thresholds, assessment states,
and supporting evidence.
```

### Alert Evaluation

```text
Evaluate the current application alert conditions.

Identify firing alerts, healthy conditions, and
unavailable telemetry.

Do not interpret missing data as evidence of recovery.
```

---

## Project Structure

The following tree highlights the principal application modules and monitoring components.

```text
ai-engineering-ops-copilot/
│
├── src/
│   └── ops_copilot/
│       ├── __init__.py
│       ├── agent.py
│       ├── server.py
│       ├── anomaly_detection.py
│       ├── prometheus_anomaly.py
│       ├── alert_service.py
│       ├── alert_store.py
│       ├── monitoring_app.py
│       ├── monitoring_runner.py
│       ├── monitoring_scheduler.py
│       ├── monitoring_cli.py
│       └── data_sources/
│           └── base.py
│
├── tests/
│   ├── test_server.py
│   ├── test_provider_router.py
│   ├── test_correlation.py
│   ├── test_data_sources.py
│   ├── test_anomaly_detection.py
│   ├── test_anomaly_mcp_protocol.py
│   ├── test_prometheus_anomaly.py
│   ├── test_alert_detection.py
│   ├── test_alert_service.py
│   ├── test_alert_store.py
│   ├── test_alert_mcp_protocol.py
│   ├── test_monitoring_app.py
│   ├── test_monitoring_runner.py
│   └── test_monitoring_scheduler.py
│
├── data/                       # Generated at runtime; Git ignored
│   └── alerts.db
│
├── provider_connectivity_check.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

This is a representative project tree rather than an exhaustive inventory of every repository file.

---

## Getting Started

### Prerequisites

- Python 3.12
- uv package manager
- Git
- Docker Desktop or Docker Engine for local Prometheus infrastructure
- At least one supported LLM API key for AI investigations

LLM API keys are not required for deterministic monitoring and alert evaluation.

### 1. Clone the Repository

```bash
git clone https://github.com/Ajzel/ai-engineering-ops-copilot.git
cd ai-engineering-ops-copilot
```

### 2. Create the Python Environment

```bash
uv venv --python 3.12
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
uv sync
```

### 4. Configure Environment Variables

Create a local `.env` file using the repository's environment template.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Configure the required provider credentials:

```env
# Primary provider
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
GROQ_MAX_TOKENS=1024

# Secondary provider configuration
OPENROUTER_API_KEY_1=your_openrouter_api_key
OPENROUTER_MODEL_1=deepseek/deepseek-v4.1-flash

# Tertiary provider configuration
OPENROUTER_API_KEY_2=your_second_openrouter_api_key
OPENROUTER_MODEL_2=z-ai/glm-5.3-flash

# OpenRouter generation limit
OPENROUTER_MAX_TOKENS=4096

# Controlled monitoring demo
OPS_COPILOT_DEMO_MODE=false
```

Configure only the providers required for your environment.

Never commit real API credentials to GitHub.

### 5. Verify Provider Connectivity

```bash
uv run python provider_connectivity_check.py
```

Expected result for each correctly configured and available provider:

```text
STATUS: SUCCESS
RESPONSE: PROVIDER_OK
```

### 6. Launch the Interactive AI Agent

```bash
uv run python src/ops_copilot/agent.py
```

The agent initialises its MCP client, discovers available tools, and accepts natural-language engineering investigation requests.

Enter the following command to exit:

```text
exit
```

---

## Running the Monitoring Infrastructure

The monitoring application, Prometheus, and monitoring scheduler run as separate processes.

### 1. Start the Monitoring Application

```bash
uv run uvicorn ops_copilot.monitoring_app:app --host 0.0.0.0 --port 8002 --no-access-log
```

Application health endpoint:

```text
http://localhost:8002/health
```

Metrics endpoint:

```text
http://localhost:8002/metrics/
```

For local-only access, use `--host 127.0.0.1` where compatible with your Prometheus networking configuration.

### 2. Configure Prometheus

The verified Windows Docker Desktop setup uses the following scrape configuration:

```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: "ops-copilot-monitoring"
    metrics_path: "/metrics/"
    static_configs:
      - targets:
          - "host.docker.internal:8002"

  - job_name: "prometheus"
    static_configs:
      - targets:
          - "localhost:9090"
```

Save this configuration as a local `prometheus.yml` file if a suitable configuration is not already present.

For a new Windows Docker Desktop setup, run:

```powershell
docker run -d `
    --name ops-copilot-prometheus `
    -p 127.0.0.1:9090:9090 `
    -v "${PWD}/prometheus.yml:/etc/prometheus/prometheus.yml:ro" `
    prom/prometheus
```

If the container already exists, start it instead:

```powershell
docker start ops-copilot-prometheus
```

The Docker networking configuration may require adjustment on Linux or other environments.

### 3. Verify Prometheus Readiness

```powershell
Invoke-RestMethod http://localhost:9090/-/ready
```

Expected result:

```text
Prometheus Server is Ready.
```

Open the Prometheus targets page:

```text
http://localhost:9090/targets
```

Verify that both configured scrape targets are UP.

### 4. Launch the Automated Monitoring Scheduler

In a separate terminal:

```bash
uv run python -m ops_copilot.monitoring_cli --interval 30
```

Custom configuration:

```bash
uv run python -m ops_copilot.monitoring_cli --interval 30 --database data/alerts.db --error-threshold 5 --latency-threshold 100
```

Display available CLI options:

```bash
uv run python -m ops_copilot.monitoring_cli --help
```

### CLI Arguments

| Argument | Default | Description |
|---|---|---|
| `--interval` | `30` | Delay between monitoring cycles in seconds. |
| `--database` | `data/alerts.db` | SQLite database path. |
| `--error-threshold` | `5` | HTTP 5xx error-rate threshold in percent. |
| `--latency-threshold` | `100` | HTTP p95 latency threshold in milliseconds. |

Stop the monitoring scheduler using Ctrl+C.

---

## Controlled Monitoring Demonstration

> Run this demonstration only against your local development application. It intentionally generates HTTP errors and slow responses.

### 1. Enable Demo Mode

Stop the existing monitoring application and restart it with demo mode enabled.

Windows PowerShell:

```powershell
$env:OPS_COPILOT_DEMO_MODE = "true"

uv run uvicorn ops_copilot.monitoring_app:app --host 0.0.0.0 --port 8002 --no-access-log
```

### 2. Generate Controlled Anomalies

Run the following in a separate PowerShell terminal:

```powershell
for ($i = 1; $i -le 60; $i++) {
    try {
        Invoke-RestMethod `
            http://localhost:8002/demo/error `
            -ErrorAction Stop | Out-Null
    }
    catch {
        if ([int]$_.Exception.Response.StatusCode -ne 500) {
            throw
        }
    }

    Invoke-RestMethod `
        http://localhost:8002/demo/slow | Out-Null

    Start-Sleep -Seconds 1
}

Write-Host "Demo traffic generation completed."
```

This generates 60 intentional HTTP errors and 60 intentional slow responses.

Allow sufficient time for Prometheus scraping and monitoring evaluation.

Exact measured values may vary depending on traffic volume, scrape timing, histogram buckets, and the rolling evaluation window.

### 3. Inspect Persisted Alerts

```bash
uv run python -c "import sqlite3; c=sqlite3.connect('data/alerts.db'); [print(r) for r in c.execute('SELECT metric, status, observed_value, threshold, updated_at FROM alerts')]; c.close()"
```

### 4. Verify Persistence Across Restarts

Stop the monitoring scheduler using Ctrl+C.

Restart it using:

```bash
uv run python -m ops_copilot.monitoring_cli --interval 30
```

Previously persisted alerts remain available in the SQLite database.

### 5. Generate Healthy Recovery Traffic

```powershell
for ($i = 1; $i -le 360; $i++) {
    Invoke-RestMethod `
        http://localhost:8002/health | Out-Null

    Start-Sleep -Seconds 1
}

Write-Host "Healthy recovery traffic completed."
```

The monitoring system should resolve active alerts when subsequent telemetry supports healthy conditions.

Resolution timing depends on the rolling evaluation window and monitoring interval.

### 6. Inspect Lifecycle Event History

```bash
uv run python -c "import sqlite3; c=sqlite3.connect('data/alerts.db'); [print(r) for r in c.execute('SELECT alert_id, event_type, COUNT(*) FROM alert_events GROUP BY alert_id, event_type')]; c.close()"
```

### 7. Disable Demo Mode

Stop the demo-enabled FastAPI process.

In the terminal where demo mode was enabled:

```powershell
Remove-Item Env:OPS_COPILOT_DEMO_MODE -ErrorAction SilentlyContinue
```

Restart the monitoring application with demo mode disabled:

```powershell
$env:OPS_COPILOT_DEMO_MODE = "false"

uv run uvicorn ops_copilot.monitoring_app:app --host 0.0.0.0 --port 8002 --no-access-log
```

---

## Testing and Code Quality

The project includes an extensive automated regression suite covering MCP tools, provider routing, observability, anomaly detection, persistent alert management, and monitoring reliability.

### Run the Complete Test Suite

```bash
uv run pytest -q --disable-warnings
```

Latest verified result:

```text
302 passed, 5 warnings in 68.57s
```

### Run Static Code Analysis

```bash
uv run ruff check .
```

Latest verified result:

```text
All checks passed!
```

### Run Monitoring-Specific Tests

```bash
uv run pytest tests/test_monitoring_app.py tests/test_monitoring_runner.py tests/test_monitoring_scheduler.py -q --disable-warnings
```

### Run Alert Persistence Tests

```bash
uv run pytest tests/test_alert_store.py tests/test_alert_service.py tests/test_alert_detection.py -q --disable-warnings
```

### Run MCP Protocol Tests

```bash
uv run pytest tests/test_alert_mcp_protocol.py tests/test_anomaly_mcp_protocol.py -q --disable-warnings
```

### Test Suite Growth

| Milestone | Passing Tests |
|---|---:|
| Earlier baseline | 91 |
| Prometheus and anomaly detection milestone | 130 |
| Phase 14 completion | 302 |

The automated test suite has grown by 211 tests, representing a 231.9% increase from the 91-test baseline.

This measures test-suite growth, not percentage-based source-code coverage.

### Validated Test Areas

- MCP tool discovery and protocol communication.
- Incident retrieval and operational evidence analysis.
- Provider configuration and priority.
- Retryable and non-retryable provider failures.
- Sequential provider fallback.
- Provider exhaustion behaviour.
- Prometheus response parsing.
- Missing and invalid telemetry.
- Threshold validation.
- Anomaly classification.
- Alert lifecycle transitions.
- SQLite persistence and transaction rollback.
- Monitoring application instrumentation.
- Metrics-scrape exclusion.
- Demo endpoint access control.
- Monitoring scheduler execution.
- Scheduler continuation after an unexpected failure.
- Alert persistence across restarts.

The latest regression run reported five existing dependency-related warnings and no failed tests.

---

## Security and Reliability

| Engineering Area | Implemented Safeguard |
|---|---|
| Credential management | Environment-based API credentials. |
| Diagnostic security | Configured API key redaction in provider diagnostic errors. |
| Repository protection | Environment files, virtual environments, and runtime databases excluded from Git. |
| Provider resilience | Sequential fallback across three configured provider entries. |
| Monitoring resilience | Recovery after unexpected monitoring-cycle failures. |
| Data validation | Threshold and measurement validation. |
| Alert integrity | Transactional SQLite lifecycle persistence. |
| Missing telemetry | Explicit insufficient-data handling. |
| Demo safety | Controlled anomaly endpoints disabled by default. |
| Resource management | MCP session cleanup and graceful scheduler shutdown. |
| AI reasoning safety | Separation of observations, hypotheses, and unknowns. |
| Code quality | Repository-wide Ruff validation. |
| Regression reliability | 302 passing automated tests. |

### Repository Hygiene

The repository excludes:

- `.env` and local environment variants.
- `.venv` virtual environments.
- Runtime `data/` directory.
- SQLite database files.
- SQLite WAL, SHM, and journal files.
- Python caches and generated build artifacts.

Before the Phase 14 commit, staged filenames and added source lines were inspected for sensitive files and common credential patterns.

No matching credentials were detected by the performed pattern-based scan.

This does not constitute a comprehensive secret scan, penetration test, or production security audit.

---

## Production-Oriented Engineering Decisions

### Deterministic Monitoring

Anomaly evaluation and alert lifecycle processing do not depend on LLM output.

This reduces unnecessary API consumption and prevents probabilistic model responses from controlling alert state.

### Persistent Alert State

SQLite provides durable local alert records and lifecycle history, allowing monitoring to resume without losing existing state after a process restart.

### Explicit Data Provenance

Synthetic operational records and measured Prometheus telemetry are distinguished throughout the investigation workflow.

### Provider Resilience

Sequential provider fallback reduces dependence on a single model configuration while maintaining explicit error handling.

### Controlled Failure Simulation

Opt-in demo endpoints allow the monitoring subsystem to be validated against intentionally generated application errors and latency anomalies.

### Failure Isolation

The independent monitoring scheduler can recover from an unexpected evaluation failure without requiring the interactive AI agent to restart.

### Modular Architecture

MCP tools, provider routing, anomaly evaluation, alert persistence, and monitoring orchestration are separated into dedicated components to improve maintainability and testability.

---

## Development Roadmap

### Completed Milestones

- [x] Python and uv project setup.
- [x] FastMCP server implementation.
- [x] Incident investigation tools.
- [x] Application log analysis.
- [x] Service metrics and distributed trace tools.
- [x] Deployment history and incident correlation.
- [x] LangChain and MCP agent integration.
- [x] Multi-provider LLM routing.
- [x] Automatic provider fallback.
- [x] Evidence-based investigation policy.
- [x] Operational data-source abstraction.
- [x] FastAPI application instrumentation.
- [x] Docker-based local Prometheus infrastructure.
- [x] Real Prometheus query integration.
- [x] Threshold-based anomaly detection.
- [x] Alert lifecycle evaluation.
- [x] Persistent SQLite alert management.
- [x] Automated monitoring runner.
- [x] Independent monitoring scheduler.
- [x] Configurable monitoring CLI.
- [x] Controlled anomaly-generation endpoints.
- [x] Live alert firing and resolution validation.
- [x] Persistence across monitoring restarts.
- [x] Scheduler failure-recovery testing.
- [x] Graceful shutdown validation.
- [x] Repository-wide lint corrections.
- [x] 302 passing regression tests.

### Phase 15 — Monitoring and Incident Management Dashboard

- [ ] Dashboard architecture and technology selection.
- [ ] Backend dashboard API endpoints.
- [ ] Frontend application setup.
- [ ] System health overview.
- [ ] Prometheus metrics visualisation.
- [ ] Active and resolved alert views.
- [ ] Historical alert lifecycle timeline.
- [ ] Incident investigation interface.
- [ ] AI-powered investigation integration.
- [ ] Loading, error, and unavailable-data states.
- [ ] Dashboard security and integration testing.

### Phase 16 — Deployment and Final Validation

- [ ] Full application containerisation.
- [ ] Deployment orchestration.
- [ ] Environment configuration validation.
- [ ] End-to-end integration testing.
- [ ] Deployment health checks.
- [ ] Final architecture documentation.
- [ ] Operational setup and troubleshooting documentation.
- [ ] Final deployment validation.

### Future Extensions

- [ ] OpenTelemetry integration.
- [ ] Grafana dashboards.
- [ ] Loki log aggregation.
- [ ] Tempo distributed tracing.
- [ ] Real production incident and deployment integrations.
- [ ] Alert notification integrations.
- [ ] Persistent cross-provider investigation memory.
- [ ] Historical incident intelligence.
- [ ] Authentication and role-based access control.
- [ ] Approval-based remediation workflows.
- [ ] Distributed monitoring and scalable persistence.

### Current Development Progress

```text
Phases 01-13   [COMPLETED]
Phase 14       [COMPLETED] Automated Monitoring
Phase 15       [PENDING]   Operations Dashboard
Phase 16       [PENDING]   Deployment and Final Validation

Overall progress: 14/16 phases - 87.5%
```

---

## Current Limitations

- Incident, application log, distributed trace, and deployment records currently use synthetic development datasets.
- Prometheus telemetry is measured from a local instrumented application rather than a production environment.
- Full production deployment has not yet been completed.
- SQLite is currently used for local persistent alert management.
- The monitoring scheduler runs as a separate process.
- Threshold-based anomaly detection is currently limited to HTTP 5xx error rate and p95 latency.
- Alert notifications and automatic incident creation are not implemented.
- OpenTelemetry, Grafana, Loki, and Tempo integrations remain future extensions.
- Provider fallback cannot guarantee availability when all configured providers are unavailable.
- Separate provider attempts do not automatically share persistent conversation memory.
- Authentication and role-based access control are not yet implemented.
- The operations dashboard remains under development planning.
- Production-scale load testing, distributed availability testing, and comprehensive security auditing remain pending.
- Automated production remediation is intentionally not implemented.

---

## Target Use Cases

The system is designed around engineering workflows such as:

- AI-assisted incident investigation.
- Site Reliability Engineering.
- Application performance monitoring.
- DevOps observability.
- AI infrastructure monitoring.
- Operational anomaly detection.
- Deployment-related incident analysis.
- Persistent alert lifecycle management.
- LLM-powered engineering productivity tools.
- Agentic AI and MCP infrastructure development.

---

## Design Philosophy

The objective is not simply to connect an LLM to operational tools.

The project explores how Agentic AI can be combined with deterministic engineering systems to create reliable operational workflows.

Core principles:

1. Retrieve evidence before reasoning.
2. Distinguish confirmed facts from hypotheses.
3. Never fabricate operational evidence.
4. Preserve alert state across failures and restarts.
5. Treat unavailable telemetry as uncertainty, not recovery.
6. Keep deterministic monitoring independent of LLM inference.
7. Validate engineering behaviour through automated tests.
8. Prefer modular, observable, and maintainable components.
9. Keep development demonstrations separate from production claims.
10. Build toward production readiness through incremental verification.

---

## Latest Verified Development Milestone

**Phase 14 — Automated Monitoring and Persistent Alert Evaluation**

Completed and published to GitHub.

- Commit: [`3f48601`](https://github.com/Ajzel/ai-engineering-ops-copilot/commit/3f486012c56fee110631919a4440ce6971645e31)
- Files changed: 24
- Insertions: 721
- Deletions: 132
- Passing tests: 302
- Ruff violations: 0
- Local and remote commit synchronisation: Verified

Next milestone: Phase 15 — Monitoring and Incident Management Dashboard.

---

## Author

**Mohammed Ajzel**

MSc Artificial Intelligence, Machine Learning and Data Science Graduate

Oracle Certified Generative AI Professional

Interests: Agentic AI, AI Engineering, Model Context Protocol, LLM Systems, Machine Learning, AI Infrastructure, and Observability.

- GitHub: [@Ajzel](https://github.com/Ajzel)
- LinkedIn: [Mohammed Ajzel](https://linkedin.com/in/muhammed-ajzel)
- Portfolio: [mohammed-ajzel.lovable.app](https://mohammed-ajzel.lovable.app/)

---

## License

This repository is currently a personal engineering project.

An explicit open-source licence should be added before distributing the project under open-source terms.

---

**Building reliable Agentic AI systems through evidence-based reasoning, resilient infrastructure, deterministic monitoring, and measurable engineering validation.**
