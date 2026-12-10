
import asyncio
import json
import sys

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def invoke_alert_tool(arguments):
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "ops_copilot.server"],
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            names = [tool.name for tool in tools.tools]

            assert "evaluate_application_alerts_tool" in names

            result = await session.call_tool(
                "evaluate_application_alerts_tool",
                arguments=arguments,
            )

            assert not result.isError

            text = next(
                item.text
                for item in result.content
                if item.type == "text"
            )

            return json.loads(text)


@pytest.mark.parametrize(
    "arguments",
    [
        {"error_threshold_percent": -1, "latency_threshold_ms": 100},
        {"error_threshold_percent": 101, "latency_threshold_ms": 100},
        {"error_threshold_percent": 5, "latency_threshold_ms": 0},
    ],
)
def test_alert_tool_rejects_invalid_thresholds(arguments):
    data = asyncio.run(invoke_alert_tool(arguments))

    assert data["error"] == "Invalid alert thresholds."
    assert data["alerts"] == []
    assert data["alert_count"] == 0
    assert data["is_simulated"] is False


@pytest.mark.parametrize(
    "arguments",
    [
        {},
        {
            "error_threshold_percent": None,
            "latency_threshold_ms": None,
        },
    ],
)
def test_alert_tool_accepts_defaults_and_null(arguments):
    data = asyncio.run(invoke_alert_tool(arguments))

    assert "error" not in data
    assert "alerts" in data
    assert "error_rate_assessment" in data
    assert "latency_assessment" in data
    assert data["error_rate_assessment"]["threshold_percent"] == 5.0
    assert data["latency_assessment"]["threshold_ms"] == 100.0
    assert data["data_source"] == "prometheus"
    assert data["is_simulated"] is False
