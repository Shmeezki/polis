# Copyright 2026 Shmeezki — Apache 2.0
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from packages.did.issuer import resolve_did_document

router = APIRouter(tags=["did"])


@router.get("/{username}/did.json")
def get_did_document(username: str):
    """Serve the W3C DID Document — resolves did:web:polis.dev:users:{username}."""
    doc = resolve_did_document(username)
    if doc is None:
        raise HTTPException(status_code=404, detail="DID not found")
    return JSONResponse(doc, media_type="application/did+ld+json")
