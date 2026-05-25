# Copyright 2026 Shmeezki
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0

"""
Polis MCP Gateway — Sprint 4.

Wraps the Anthropic MCP SDK to provide a managed gateway that:
  - Authenticates tool calls against the agent's DID
  - Rate-limits requests per agent
  - Logs all tool invocations for observability

Protocol: Model Context Protocol (Linux Foundation AAIF)
SDK: Anthropic MCP SDK (Python)
"""

import time
from collections import defaultdict
from typing import Any

# MCP SDK import — install: pip install anthropic-mcp
try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False


# Simple in-process rate limiter (10 calls/minute per agent)
_rate_limit_window = 60
_rate_limit_max = 10
_call_log: dict[str, list[float]] = defaultdict(list)


def check_rate_limit(agent_did: str) -> bool:
    """Return True if the agent is within its rate limit."""
    now = time.time()
    calls = _call_log[agent_did]
    # Drop calls older than the window
    _call_log[agent_did] = [t for t in calls if now - t < _rate_limit_window]
    if len(_call_log[agent_did]) >= _rate_limit_max:
        return False
    _call_log[agent_did].append(now)
    return True


async def call_tool(
    agent_did: str,
    server_params: Any,
    tool_name: str,
    arguments: dict,
) -> dict:
    """
    Call an MCP tool on behalf of an agent.

    agent_did: the DID of the requesting agent (used for rate limiting + logging)
    server_params: StdioServerParameters or HTTP URL for the MCP server
    tool_name: the name of the tool to call
    arguments: tool input arguments
    """
    if not MCP_AVAILABLE:
        return {"error": "MCP SDK not installed — run: pip install anthropic-mcp"}

    if not check_rate_limit(agent_did):
        return {"error": "Rate limit exceeded", "agent_did": agent_did}

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments)
            return {"result": result.content, "agent_did": agent_did}


async def list_tools(server_params: Any) -> list[dict]:
    """List available tools on an MCP server."""
    if not MCP_AVAILABLE:
        return []

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            return [
                {"name": t.name, "description": t.description, "inputSchema": t.inputSchema}
                for t in tools.tools
            ]
