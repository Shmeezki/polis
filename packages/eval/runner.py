# Copyright 2026 Shmeezki
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0

"""
Eval runner — Sprint 4/5 implementation.

Orchestrates eval runs in a sandboxed environment (Docker in Sprints 4–5,
Firecracker microVMs in Sprint 11+). After a run completes, issues a signed
W3C VC via packages.vc.issuer.

Supported eval types:
  - promptfoo  (YAML-based, uses promptfoo CLI)
  - inspect_ai (Python-based, uses Anthropic inspect_ai library)
"""

import asyncio
import hashlib
import json
import os
import subprocess
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from packages.did.issuer import get_private_key
from packages.vc.issuer import issue_eval_credential

SANDBOX_BACKEND: Literal["docker", "firecracker"] = os.environ.get(
    "SANDBOX_BACKEND", "docker"
)
POLIS_ISSUER_USERNAME = os.environ.get("POLIS_ISSUER_USERNAME", "polis-platform")


@dataclass
class EvalSpec:
    name: str
    type: Literal["promptfoo", "inspect_ai"]
    path: str
    timeout_seconds: int = 300
    sandbox: Literal["docker", "firecracker"] = "docker"


@dataclass
class EvalResult:
    eval_name: str
    agent_did: str
    passed: bool
    score: float
    raw_output: str
    sandbox_image_digest: str
    started_at: str
    finished_at: str
    credential: dict = field(default_factory=dict)


async def run_eval(agent_did: str, spec: EvalSpec, repo_path: Path) -> EvalResult:
    """
    Run a single eval in a sandbox and return a signed EvalResult.

    agent_did: the DID of the agent being evaluated
    spec: which eval to run
    repo_path: local path to the agent's repo
    """
    started_at = datetime.now(timezone.utc).isoformat()

    if spec.type == "promptfoo":
        passed, score, raw_output, image_digest = await _run_promptfoo(spec, repo_path)
    elif spec.type == "inspect_ai":
        passed, score, raw_output, image_digest = await _run_inspect_ai(spec, repo_path)
    else:
        raise ValueError(f"Unknown eval type: {spec.type}")

    finished_at = datetime.now(timezone.utc).isoformat()

    # Sign the result as a W3C VC
    private_key = get_private_key(POLIS_ISSUER_USERNAME)
    credential = {}
    if private_key:
        credential = issue_eval_credential(
            agent_did=agent_did,
            eval_name=spec.name,
            passed=passed,
            score=score,
            sandbox_image_digest=image_digest,
            private_key=private_key,
        )

    return EvalResult(
        eval_name=spec.name,
        agent_did=agent_did,
        passed=passed,
        score=score,
        raw_output=raw_output,
        sandbox_image_digest=image_digest,
        started_at=started_at,
        finished_at=finished_at,
        credential=credential,
    )


# ---------------------------------------------------------------------------
# Sandbox backends
# ---------------------------------------------------------------------------

async def _run_promptfoo(
    spec: EvalSpec, repo_path: Path
) -> tuple[bool, float, str, str]:
    eval_path = repo_path / spec.path
    cmd = ["npx", "promptfoo", "eval", "--config", str(eval_path), "--output", "json"]

    result = await _run_in_sandbox(cmd, repo_path, spec.timeout_seconds)
    image_digest = _digest_of_command(cmd)

    try:
        data = json.loads(result)
        results = data.get("results", {}).get("results", [])
        passed_count = sum(1 for r in results if r.get("success"))
        total = len(results)
        score = passed_count / total if total > 0 else 0.0
        passed = score >= 0.8
    except (json.JSONDecodeError, KeyError):
        score = 0.0
        passed = False

    return passed, score, result, image_digest


async def _run_inspect_ai(
    spec: EvalSpec, repo_path: Path
) -> tuple[bool, float, str, str]:
    eval_path = repo_path / spec.path
    cmd = ["python", "-m", "inspect_ai", "eval", str(eval_path)]

    result = await _run_in_sandbox(cmd, repo_path, spec.timeout_seconds)
    image_digest = _digest_of_command(cmd)

    # inspect_ai writes results to a log file — minimal parsing for now
    passed = "succeeded" in result.lower()
    score = 1.0 if passed else 0.0

    return passed, score, result, image_digest


async def _run_in_sandbox(
    cmd: list[str], cwd: Path, timeout: int
) -> str:
    """
    Execute cmd inside a Docker container (Firecracker in Sprint 11+).

    Network access is disabled (--network none) for security.
    Memory is capped at 512 MB.
    """
    if SANDBOX_BACKEND == "docker":
        docker_cmd = [
            "docker", "run", "--rm",
            "--network", "none",
            "--memory", "512m",
            "--cpus", "1",
            "-v", f"{cwd}:/workspace:ro",
            "-w", "/workspace",
            "python:3.12-slim",
        ] + cmd
    else:
        # Firecracker backend — Sprint 11
        docker_cmd = cmd

    proc = await asyncio.create_subprocess_exec(
        *docker_cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
        cwd=str(cwd),
    )

    try:
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=timeout)
        return stdout.decode(errors="replace")
    except asyncio.TimeoutError:
        proc.kill()
        return f"Eval timed out after {timeout}s"


def _digest_of_command(cmd: list[str]) -> str:
    """Placeholder image digest — replace with actual Docker image digest in Sprint 4."""
    return "sha256:" + hashlib.sha256(" ".join(cmd).encode()).hexdigest()
