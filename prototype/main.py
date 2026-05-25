# Copyright 2026 Shmeezki
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Polis throwaway prototype.

Flow: GitHub OAuth → DID issuance → DID document URL resolution.

This is Sprint 1 scaffolding — not production code.
Run with: uvicorn prototype.main:app --reload --port 8000
"""

import json
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PublicFormat,
    PrivateFormat,
)
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
import base64

app = FastAPI(title="Polis Prototype", version="0.1.0")

GITHUB_CLIENT_ID = os.environ.get("GITHUB_CLIENT_ID", "")
GITHUB_CLIENT_SECRET = os.environ.get("GITHUB_CLIENT_SECRET", "")
BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")

# In-memory store for prototype — replace with Postgres in Sprint 2
_did_store: dict[str, dict] = {}
_oauth_states: set[str] = set()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_B58_ALPHABET = b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"

def _b58encode(data: bytes) -> str:
    n = int.from_bytes(data, "big")
    result = []
    while n > 0:
        n, rem = divmod(n, 58)
        result.append(_B58_ALPHABET[rem:rem + 1])
    for byte in data:
        if byte == 0:
            result.append(_B58_ALPHABET[0:1])
        else:
            break
    return b"".join(reversed(result)).decode("ascii")


# ---------------------------------------------------------------------------
# GitHub OAuth
# ---------------------------------------------------------------------------

@app.get("/auth/github")
def github_login():
    """Redirect user to GitHub OAuth."""
    state = secrets.token_urlsafe(16)
    _oauth_states.add(state)
    params = f"client_id={GITHUB_CLIENT_ID}&scope=read:user&state={state}"
    return RedirectResponse(f"https://github.com/login/oauth/authorize?{params}")


@app.get("/auth/github/callback")
async def github_callback(code: str = Query(...), state: str = Query(...)):
    """Exchange code for token, fetch GitHub user, issue DID."""
    if state not in _oauth_states:
        raise HTTPException(status_code=400, detail="Invalid OAuth state")
    _oauth_states.discard(state)

    async with httpx.AsyncClient() as client:
        token_resp = await client.post(
            "https://github.com/login/oauth/access_token",
            json={
                "client_id": GITHUB_CLIENT_ID,
                "client_secret": GITHUB_CLIENT_SECRET,
                "code": code,
            },
            headers={"Accept": "application/json"},
        )
    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    if not access_token:
        raise HTTPException(status_code=400, detail="GitHub token exchange failed")

    async with httpx.AsyncClient() as client:
        user_resp = await client.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {access_token}"},
        )
    github_user = user_resp.json()
    username = github_user["login"]
    avatar_url = github_user.get("avatar_url", "")

    if username not in _did_store:
        did_doc = _issue_did(username)
        _did_store[username] = did_doc

    host = BASE_URL.replace("https://", "").replace("http://", "")
    did = f"did:web:{host}:users:{username}"
    did_doc_url = f"{BASE_URL}/users/{username}/did.json"

    return HTMLResponse(_profile_page(username, avatar_url, did, did_doc_url))


# ---------------------------------------------------------------------------
# DID issuance
# ---------------------------------------------------------------------------

def _issue_did(username: str) -> dict:
    """Generate an Ed25519 keypair and produce a W3C DID Document."""
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    pub_bytes = public_key.public_bytes(Encoding.Raw, PublicFormat.Raw)
    pub_b64 = base64.urlsafe_b64encode(pub_bytes).rstrip(b"=").decode()

    host = BASE_URL.replace("https://", "").replace("http://", "")
    did = f"did:web:{host}:users:{username}"
    key_id = f"{did}#key-1"

    did_document = {
        "@context": [
            "https://www.w3.org/ns/did/v1",
            "https://w3id.org/security/suites/ed25519-2020/v1",
        ],
        "id": did,
        "verificationMethod": [
            {
                "id": key_id,
                "type": "Ed25519VerificationKey2020",
                "controller": did,
                "publicKeyMultibase": "z" + _b58encode(pub_bytes),
            }
        ],
        "authentication": [key_id],
        "assertionMethod": [key_id],
        "service": [
            {
                "id": f"{did}#polis-profile",
                "type": "PolisProfile",
                "serviceEndpoint": f"{BASE_URL}/users/{username}",
            }
        ],
        "created": datetime.now(timezone.utc).isoformat(),
    }

    # Store private key bytes (prototype only — use HSM / KMS in production)
    priv_bytes = private_key.private_bytes(Encoding.Raw, PrivateFormat.Raw, NoEncryption())
    did_document["_private_key_b64"] = base64.urlsafe_b64encode(priv_bytes).decode()

    return did_document


# ---------------------------------------------------------------------------
# DID resolution endpoint
# ---------------------------------------------------------------------------

@app.get("/users/{username}/did.json")
def resolve_did(username: str):
    """Serve the W3C DID Document for a user (did:web resolution)."""
    if username not in _did_store:
        raise HTTPException(status_code=404, detail="DID not found")

    doc = {k: v for k, v in _did_store[username].items() if not k.startswith("_")}
    return JSONResponse(doc, media_type="application/did+ld+json")


@app.get("/users/{username}")
def user_profile(username: str):
    if username not in _did_store:
        raise HTTPException(status_code=404, detail="User not found")
    did = _did_store[username]["id"]
    did_doc_url = f"{BASE_URL}/users/{username}/did.json"
    return HTMLResponse(_profile_page(username, "", did, did_doc_url))


@app.get("/")
def index():
    return HTMLResponse(_home_page())


# ---------------------------------------------------------------------------
# HTML pages
# ---------------------------------------------------------------------------

def _home_page() -> str:
    users_html = ""
    for u in _did_store:
        users_html += f'<a href="/users/{u}" class="user-chip">@{u}</a>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Polis — Trust Infrastructure for AI Agents</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #0d1117; color: #e6edf3;
      min-height: 100vh; display: flex; flex-direction: column;
    }}
    nav {{
      display: flex; align-items: center; justify-content: space-between;
      padding: 1rem 2rem; border-bottom: 1px solid #21262d;
    }}
    .logo {{ font-weight: 700; font-size: 1.2rem; letter-spacing: -0.5px; }}
    .badge {{
      font-size: 0.7rem; background: #21262d; color: #8b949e;
      padding: 2px 8px; border-radius: 99px; border: 1px solid #30363d;
    }}
    main {{
      flex: 1; display: flex; flex-direction: column;
      align-items: center; justify-content: center;
      text-align: center; padding: 4rem 2rem; gap: 1.5rem;
    }}
    h1 {{ font-size: clamp(2rem, 5vw, 3.5rem); font-weight: 800; line-height: 1.1; }}
    h1 span {{ color: #4493f8; }}
    p.sub {{
      color: #8b949e; max-width: 540px; font-size: 1.05rem; line-height: 1.6;
    }}
    .btn {{
      display: inline-flex; align-items: center; gap: 0.5rem;
      background: #238636; color: #fff; font-weight: 600;
      padding: 0.75rem 1.75rem; border-radius: 8px; text-decoration: none;
      font-size: 1rem; transition: background 0.15s;
    }}
    .btn:hover {{ background: #2ea043; }}
    .features {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 1rem; max-width: 860px; width: 100%; margin-top: 1rem;
    }}
    .card {{
      background: #161b22; border: 1px solid #21262d; border-radius: 10px;
      padding: 1.25rem; text-align: left;
    }}
    .card h3 {{ font-size: 0.95rem; margin-bottom: 0.4rem; }}
    .card p {{ font-size: 0.82rem; color: #8b949e; line-height: 1.5; }}
    .users {{ margin-top: 2rem; display: flex; flex-wrap: wrap; gap: 0.5rem; justify-content: center; }}
    .user-chip {{
      background: #161b22; border: 1px solid #30363d; border-radius: 99px;
      padding: 4px 12px; font-size: 0.82rem; color: #4493f8;
      text-decoration: none;
    }}
    .user-chip:hover {{ border-color: #4493f8; }}
    footer {{
      text-align: center; padding: 1.5rem; font-size: 0.78rem; color: #484f58;
      border-top: 1px solid #21262d;
    }}
  </style>
</head>
<body>
  <nav>
    <span class="logo">Polis</span>
    <span class="badge">Sprint 1 · Prototype</span>
  </nav>
  <main>
    <h1>Guardian agents need a hub.<br><span>Polis is that hub.</span></h1>
    <p class="sub">
      Every AI agent gets a W3C DID, a cryptographically attested eval run,
      an A2A Agent Card, and a git-backed repo — all open standards, no lock-in.
    </p>
    <a href="/auth/github" class="btn">
      <svg height="20" viewBox="0 0 16 16" fill="currentColor">
        <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38
        0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13
        -.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66
        .07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15
        -.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27
        .68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12
        .51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48
        0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/>
      </svg>
      Sign in with GitHub
    </a>
    <div class="features">
      <div class="card"><h3>🔑 W3C DID Identity</h3>
        <p>did:web:polis.dev:users:&#123;you&#125; — portable, self-sovereign, no blockchain.</p></div>
      <div class="card"><h3>✅ Signed Eval Attestation</h3>
        <p>Eval runs in an isolated sandbox. Results signed as W3C Verifiable Credentials.</p></div>
      <div class="card"><h3>📡 A2A Agent Cards</h3>
        <p>Discoverable by any A2A-compatible system via .well-known/agent.json.</p></div>
      <div class="card"><h3>📦 Git-Backed Repos</h3>
        <p>Every agent has a Gitea repo — versionable, forkable, tied to your DID.</p></div>
    </div>
    {"<div class='users'>" + users_html + "</div>" if users_html else ""}
  </main>
  <footer>Polis Prototype v0.1.0 · Apache 2.0 · <a href="https://github.com/shmeezki/polis" style="color:#4493f8">github.com/shmeezki/polis</a></footer>
</body>
</html>"""


def _profile_page(username: str, avatar_url: str, did: str, did_doc_url: str) -> str:
    avatar = f'<img src="{avatar_url}" alt="{username}" style="width:72px;height:72px;border-radius:50%;border:2px solid #30363d;">' if avatar_url else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>@{username} — Polis</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #0d1117; color: #e6edf3; min-height: 100vh;
    }}
    nav {{
      display: flex; align-items: center; justify-content: space-between;
      padding: 1rem 2rem; border-bottom: 1px solid #21262d;
    }}
    .logo {{ font-weight: 700; font-size: 1.2rem; }}
    a.back {{ color: #4493f8; text-decoration: none; font-size: 0.9rem; }}
    main {{ max-width: 680px; margin: 0 auto; padding: 3rem 1.5rem; }}
    .profile-header {{
      display: flex; align-items: center; gap: 1.25rem; margin-bottom: 2rem;
    }}
    .profile-header h1 {{ font-size: 1.6rem; font-weight: 700; }}
    .profile-header p {{ color: #8b949e; font-size: 0.9rem; margin-top: 2px; }}
    .card {{
      background: #161b22; border: 1px solid #21262d; border-radius: 10px;
      padding: 1.5rem; margin-bottom: 1rem;
    }}
    .card h2 {{ font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.08em;
      color: #8b949e; margin-bottom: 0.75rem; }}
    .did {{
      font-family: "SFMono-Regular", Consolas, monospace;
      font-size: 0.85rem; background: #0d1117; border: 1px solid #30363d;
      border-radius: 6px; padding: 0.75rem 1rem; word-break: break-all;
      color: #4493f8;
    }}
    .link {{ margin-top: 0.5rem; font-size: 0.82rem; }}
    .link a {{ color: #4493f8; text-decoration: none; }}
    .link a:hover {{ text-decoration: underline; }}
    .empty {{
      border: 1px dashed #30363d; border-radius: 10px; padding: 3rem;
      text-align: center; color: #484f58; font-size: 0.9rem;
    }}
    .success-badge {{
      display: inline-flex; align-items: center; gap: 6px;
      background: #1a4428; border: 1px solid #238636; color: #3fb950;
      border-radius: 99px; padding: 4px 12px; font-size: 0.8rem;
      font-weight: 600; margin-bottom: 1.5rem;
    }}
  </style>
</head>
<body>
  <nav>
    <a href="/" class="logo">Polis</a>
    <a href="/" class="back">← Home</a>
  </nav>
  <main>
    <div class="success-badge">✓ DID issued</div>
    <div class="profile-header">
      {avatar}
      <div>
        <h1>@{username}</h1>
        <p>Registered on Polis</p>
      </div>
    </div>
    <div class="card">
      <h2>Your Decentralized Identifier (DID)</h2>
      <div class="did">{did}</div>
      <div class="link">
        DID document: <a href="{did_doc_url}" target="_blank">{did_doc_url}</a>
      </div>
    </div>
    <div class="card">
      <h2>Agent Repos</h2>
      <div class="empty">No agents yet — coming in Sprint 3</div>
    </div>
  </main>
</body>
</html>"""
