"""Claude-powered agent with tool-use."""
import json
import uuid
from datetime import datetime, timezone
from typing import AsyncGenerator

import anthropic

from agent.config import ANTHROPIC_API_KEY
from agent.tools import (
    get_pipeline_runs,
    trigger_pipeline,
    get_finance_metrics,
    get_budget_summary,
)

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

TOOLS = [
    {
        "name": "get_pipeline_runs",
        "description": "Get the latest CI/CD pipeline run statuses.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "trigger_pipeline",
        "description": "Trigger a CI/CD pipeline workflow.",
        "input_schema": {
            "type": "object",
            "properties": {
                "workflow_id": {"type": "string", "description": "Workflow filename, e.g. main.yml"},
                "ref": {"type": "string", "description": "Branch or tag to run on"},
            },
            "required": [],
        },
    },
    {
        "name": "get_finance_metrics",
        "description": "Get current finance KPIs and metrics.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "get_budget_summary",
        "description": "Get the budget allocation and spending summary.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
]

SYSTEM_PROMPT = """You are a finance CI/CD automation agent. Your job is to:
- Monitor and report on CI/CD pipeline statuses
- Trigger pipelines when asked
- Report on finance metrics and budget data
- Summarise findings clearly and concisely

Always use the available tools to fetch real data before answering."""


def _log(level: str, message: str, tool_name: str | None = None) -> dict:
    return {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "message": message,
        "tool_name": tool_name,
    }


async def _run_tool(name: str, inputs: dict) -> str:
    if name == "get_pipeline_runs":
        result = await get_pipeline_runs()
    elif name == "trigger_pipeline":
        result = await trigger_pipeline(**inputs)
    elif name == "get_finance_metrics":
        result = get_finance_metrics()
    elif name == "get_budget_summary":
        result = get_budget_summary()
    else:
        result = {"error": f"Unknown tool: {name}"}
    return json.dumps(result, default=str)


async def run_agent(instruction: str) -> AsyncGenerator[dict, None]:
    """Run the agent and yield log entries as they are produced."""
    logs: list[dict] = []
    messages = [{"role": "user", "content": instruction}]

    yield _log("info", f"Starting agent: {instruction}")

    while True:
        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        # Collect assistant message content
        assistant_content = []
        for block in response.content:
            if block.type == "text":
                assistant_content.append({"type": "text", "text": block.text})
                yield _log("result", block.text)
            elif block.type == "tool_use":
                assistant_content.append({
                    "type": "tool_use",
                    "id": block.id,
                    "name": block.name,
                    "input": block.input,
                })
                yield _log("tool_call", f"Calling tool: {block.name}", tool_name=block.name)

        messages.append({"role": "assistant", "content": assistant_content})

        if response.stop_reason != "tool_use":
            break

        # Execute all tool calls
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                result_str = await _run_tool(block.name, block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result_str,
                })
                yield _log("info", f"Tool {block.name} returned data", tool_name=block.name)

        messages.append({"role": "user", "content": tool_results})

    yield _log("info", "Agent run complete.")
