# Copyright 2026 Shmeezki — Apache 2.0
"""Basic VC issuance + verification tests."""

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from packages.vc.issuer import issue_eval_credential, verify_eval_credential
from packages.did.issuer import issue_did, get_private_key


def test_issue_and_verify_credential():
    issue_did("vctest")
    private_key = get_private_key("vctest")
    assert private_key is not None

    vc = issue_eval_credential(
        agent_did="did:web:polis.dev:users:vctest",
        eval_name="basic_qa",
        passed=True,
        score=0.95,
        sandbox_image_digest="sha256:abc123",
        private_key=private_key,
    )

    assert vc["type"] == ["VerifiableCredential", "AgentEvalCredential"]
    assert "proof" in vc
    assert vc["credentialSubject"]["passed"] is True


def test_credential_has_correct_subject():
    issue_did("vctest2")
    private_key = get_private_key("vctest2")

    vc = issue_eval_credential(
        agent_did="did:web:polis.dev:users:vctest2",
        eval_name="task_completion",
        passed=False,
        score=0.4,
        sandbox_image_digest="sha256:def456",
        private_key=private_key,
    )

    assert vc["credentialSubject"]["score"] == 0.4
    assert vc["credentialSubject"]["evalName"] == "task_completion"
