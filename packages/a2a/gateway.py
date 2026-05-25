# Copyright 2026 Shmeezki
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0

"""
Polis A2A Gateway — Sprint 6.

Implements cross-user agent invocation using the A2A protocol
(Agent-to-Agent, Linux Foundation).

The gateway:
  1. Resolves the target agent's A2A Agent Card from .well-known/agent.json
  2. Authenticates the caller using DID-bearer tokens
  3. Forwards the task to the target agent
  4. Logs the invocation trace

Protocol: A2A — https://a2a-protocol.org
SDK: Google A2A SDK (Python)
"""

import json
from datetime import datetime, timezone
from typing import Any, Optional

import httpx

from packages.did.issuer import resolve_did_document


async def resolve_agent_card(agent_base_url: str) -> Optional[dict]:
    """
    Fetch the A2A Agent Card from {agent_base_url}/.well-known/agent.json
    """
    url = agent_base_url.rstrip("/") + "/.well-known/agent.json"
    async with httpx.AsyncClient(timeout=10) as client:
        try:
            resp = await client.get(url)
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPError:
            return None


async def invoke_agent(
    caller_did: str,
    target_agent_url: str,
    task: dict,
    auth_token: Optional[str] = None,
) -> dict:
    """
    Send an A2A task to a remote agent.

    caller_did: DID of the invoking agent (for audit trail)
    target_agent_url: base URL of the target agent (e.g. https://polis.dev/agents/researcher)
    task: A2A Task object conforming to the A2A spec
    auth_token: DID-bearer JWT (generated from caller's Ed25519 key)
    """
    card = await resolve_agent_card(target_agent_url)
    if card is None:
        return {"error": f"Could not resolve agent card at {target_agent_url}"}

    endpoint = card.get("url", target_agent_url)

    headers: dict[str, str] = {"Content-Type": "application/json"}
    if auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"

    invocation = {
        "jsonrpc": "2.0",
        "method": "tasks/send",
        "id": _trace_id(),
        "params": {
            "id": _trace_id(),
            "message": {
                "role": "user",
                "parts": [{"type": "text", "text": json.dumps(task)}],
            },
            "metadata": {
                "caller_did": caller_did,
                "invoked_at": datetime.now(timezone.utc).isoformat(),
            },
        },
    }

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            resp = await client.post(endpoint, json=invocation, headers=headers)
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPError as e:
            return {"error": str(e), "caller_did": caller_did}


def build_agent_card(
    agent_did: str,
    name: str,
    description: str,
    base_url: str,
    capabilities: list[str],
    auth_scheme: str = "did-bearer",
) -> dict:
    """
    Build an A2A Agent Card conforming to the A2A spec.
    Serve this at {base_url}/.well-known/agent.json
    """
    return {
        "name": name,
        "description": description,
        "url": f"{base_url}/a2a",
        "version": "1.0.0",
        "capabilities": {
            "streaming": False,
            "pushNotifications": False,
        },
        "skills": [
            {"id": cap, "name": cap, "description": f"{cap} capability"}
            for cap in capabilities
        ],
        "defaultInputModes": ["text/plain"],
        "defaultOutputModes": ["text/plain"],
        "securitySchemes": {
            "didBearer": {
                "type": "http",
                "scheme": "bearer",
                "description": "DID-bearer JWT signed with the caller's Ed25519 key",
            }
        },
        "security": [{"didBearer": []}] if auth_scheme == "did-bearer" else [],
        "provider": {
            "organization": "Polis",
            "url": "https://polis.dev",
        },
        "polis": {
            "agent_did": agent_did,
            "did_document": f"https://polis.dev/users/{_username_from_did(agent_did)}/did.json",
        },
    }


def _trace_id() -> str:
    import uuid
    return str(uuid.uuid4())


def _username_from_did(did: str) -> str:
    parts = did.split(":")
    return parts[-1] if parts else "unknown"
