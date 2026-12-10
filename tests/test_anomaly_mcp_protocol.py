
import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def verify_anomaly_tool():
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "ops_copilot.server"],
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            names = [tool.name for tool in tools.tools]
            assert len(names) == 12
            assert "assess_application_anomalies" in names
            assert "evaluate_application_alerts_tool" in names


            result = await session.call_tool(
                "assess_application_anomalies",
                arguments={
                    "error_threshold_percent": -1,
                    "latency_threshold_ms": 100,
                },
            )

            assert not result.isError

            text = next(
                item.text
                for item in result.content
                if item.type == "text"
            )
            data = json.loads(text)

            assert data["error"] == "Invalid anomaly thresholds."
            assert data["data_source"] == "prometheus"
            assert data["is_simulated"] is False


def test_anomaly_tool_over_mcp_protocol():
    asyncio.run(verify_anomaly_tool())


async def verify_null_thresholds():
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "ops_copilot.server"],
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "assess_application_anomalies",
                arguments={
                    "error_threshold_percent": None,
                    "latency_threshold_ms": None,
                },
            )

            assert not result.isError

            text = next(
                item.text
                for item in result.content
                if item.type == "text"
            )

            data = json.loads(text)

            assert "error_rate_assessment" in data
            assert "latency_assessment" in data
            assert data["error_rate_assessment"]["threshold_percent"] == 5.0
            assert data["latency_assessment"]["threshold_ms"] == 100.0
            assert data["data_source"] == "prometheus"
            assert data["is_simulated"] is False


def test_anomaly_tool_accepts_null_thresholds_over_mcp():
    asyncio.run(verify_null_thresholds())
