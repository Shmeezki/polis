# Copyright 2026 Shmeezki — Apache 2.0
"""Basic DID issuance tests."""

from packages.did.issuer import issue_did, resolve_did_document


def test_issue_did_returns_document():
    doc = issue_did("testuser")
    assert doc["id"].endswith(":testuser")
    assert len(doc["verificationMethod"]) == 1


def test_resolve_strips_private_key():
    issue_did("testuser2")
    pub = resolve_did_document("testuser2")
    assert "_private_key_b64" not in pub


def test_did_document_has_required_fields():
    doc = issue_did("testuser3")
    assert "@context" in doc
    assert "authentication" in doc
    assert "assertionMethod" in doc
    assert "service" in doc
