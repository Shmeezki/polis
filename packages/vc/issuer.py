# Copyright 2026 Shmeezki
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0

"""
Verifiable Credential issuance for Polis eval attestations.

Spec: W3C VC Data Model v2.0 — https://www.w3.org/TR/vc-data-model/

A signed VC is produced after each sandboxed eval run. It attests:
  - which agent was evaluated
  - which eval suite was run
  - the pass/fail result and score
  - the cryptographic hash of the sandbox image used

The VC is signed with the issuer's Ed25519 key (Polis platform DID).
"""

import base64
import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


POLIS_ISSUER_DID = "did:web:polis.dev"


def issue_eval_credential(
    agent_did: str,
    eval_name: str,
    passed: bool,
    score: float,
    sandbox_image_digest: str,
    private_key: Ed25519PrivateKey,
    issuer_did: str = POLIS_ISSUER_DID,
) -> dict:
    """
    Create and sign a W3C VC v2.0 attesting an eval result.

    Returns a JSON-LD Verifiable Credential with a DataIntegrityProof
    (Ed25519Signature2020).
    """
    now = datetime.now(timezone.utc).isoformat()

    credential: dict[str, Any] = {
        "@context": [
            "https://www.w3.org/ns/credentials/v2",
            "https://polis.dev/contexts/eval/v1",
        ],
        "type": ["VerifiableCredential", "AgentEvalCredential"],
        "issuer": issuer_did,
        "validFrom": now,
        "credentialSubject": {
            "id": agent_did,
            "evalName": eval_name,
            "passed": passed,
            "score": score,
            "sandboxImageDigest": sandbox_image_digest,
            "evaluatedAt": now,
        },
    }

    proof = _sign(credential, private_key, issuer_did)
    credential["proof"] = proof
    return credential


def verify_eval_credential(vc: dict, public_key_multibase: str) -> bool:
    """
    Verify the DataIntegrityProof on a VC.

    public_key_multibase: the 'z'-prefixed base58btc Ed25519 public key
    from the issuer's DID document.
    """
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    proof = vc.get("proof", {})
    proof_value_b64 = proof.get("proofValue", "")
    if not proof_value_b64:
        return False

    doc_without_proof = {k: v for k, v in vc.items() if k != "proof"}
    canonical = _canonicalize(doc_without_proof)
    digest = hashlib.sha256(canonical).digest()

    sig_bytes = base64.urlsafe_b64decode(proof_value_b64 + "==")

    # Decode multibase base58btc public key
    pub_raw = _b58decode(public_key_multibase.lstrip("z"))
    public_key = Ed25519PublicKey.from_public_bytes(pub_raw)

    try:
        public_key.verify(sig_bytes, digest)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _sign(credential: dict, private_key: Ed25519PrivateKey, issuer_did: str) -> dict:
    canonical = _canonicalize(credential)
    digest = hashlib.sha256(canonical).digest()
    sig_bytes = private_key.sign(digest)
    sig_b64 = base64.urlsafe_b64encode(sig_bytes).rstrip(b"=").decode()

    return {
        "type": "DataIntegrityProof",
        "cryptosuite": "eddsa-rdfc-2022",
        "created": datetime.now(timezone.utc).isoformat(),
        "verificationMethod": f"{issuer_did}#key-1",
        "proofPurpose": "assertionMethod",
        "proofValue": sig_b64,
    }


def _canonicalize(obj: dict) -> bytes:
    """Deterministic JSON serialization (RFC 8785 subset)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


_BASE58_ALPHABET = b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_BASE58_MAP = {ch: i for i, ch in enumerate(_BASE58_ALPHABET)}


def _b58decode(s: str) -> bytes:
    n = 0
    for ch in s.encode("ascii"):
        n = n * 58 + _BASE58_MAP[ch]
    result = []
    while n > 0:
        result.append(n & 0xFF)
        n >>= 8
    return bytes(reversed(result))
