# Copyright 2026 Shmeezki
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0

"""
DID issuance and resolution for did:web.

Spec: W3C DID Core v1.0 — https://www.w3.org/TR/did-core/
Method: did:web — https://w3c-ccg.github.io/did-method-web/

DID format: did:web:polis.dev:users:{github_username}
Resolution:  GET https://polis.dev/users/{github_username}/did.json
"""

import base64
import os
from datetime import datetime, timezone
from typing import Optional

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PublicFormat,
    PrivateFormat,
)

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")

# In-memory store — replace with Postgres + KMS in Sprint 2
_did_store: dict[str, dict] = {}


def issue_did(github_username: str) -> dict:
    """
    Generate an Ed25519 keypair and create a W3C DID Document.

    Returns the full DID document (including private key in _private_key_b64
    for prototype use — store in KMS in production).
    """
    if github_username in _did_store:
        return _did_store[github_username]

    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    pub_raw = public_key.public_bytes(Encoding.Raw, PublicFormat.Raw)
    priv_raw = private_key.private_bytes(Encoding.Raw, PrivateFormat.Raw, NoEncryption())

    host = BASE_URL.replace("https://", "").replace("http://", "")
    did = f"did:web:{host}:users:{github_username}"
    key_id = f"{did}#key-1"

    # multibase-encode with base58btc prefix 'z'
    pub_multibase = "z" + _b58encode(pub_raw)

    doc: dict = {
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
                "publicKeyMultibase": pub_multibase,
            }
        ],
        "authentication": [key_id],
        "assertionMethod": [key_id],
        "service": [
            {
                "id": f"{did}#polis-profile",
                "type": "PolisProfile",
                "serviceEndpoint": f"{BASE_URL}/users/{github_username}",
            }
        ],
        "created": datetime.now(timezone.utc).isoformat(),
        # Private key stored here for prototype only — use KMS in production
        "_private_key_b64": base64.urlsafe_b64encode(priv_raw).decode(),
    }

    _did_store[github_username] = doc
    return doc


def resolve_did_document(github_username: str) -> Optional[dict]:
    """Return the public DID document, stripping private fields."""
    doc = _did_store.get(github_username)
    if doc is None:
        return None
    return {k: v for k, v in doc.items() if not k.startswith("_")}


def get_private_key(github_username: str) -> Optional[Ed25519PrivateKey]:
    """Load the Ed25519 private key for signing (prototype — use KMS in production)."""
    doc = _did_store.get(github_username)
    if doc is None:
        return None
    priv_raw = base64.urlsafe_b64decode(doc["_private_key_b64"])
    return Ed25519PrivateKey.from_private_bytes(priv_raw)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_BASE58_ALPHABET = b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def _b58encode(data: bytes) -> str:
    """Minimal base58btc encoder (no dependency on base58 library)."""
    n = int.from_bytes(data, "big")
    result = []
    while n > 0:
        n, rem = divmod(n, 58)
        result.append(_BASE58_ALPHABET[rem:rem + 1])
    # Leading zero bytes
    for byte in data:
        if byte == 0:
            result.append(_BASE58_ALPHABET[0:1])
        else:
            break
    return b"".join(reversed(result)).decode("ascii")
