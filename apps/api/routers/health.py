# Copyright 2026 Shmeezki — Apache 2.0
from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter(tags=["health"])


@router.get("/healthz")
def health_check():
    return JSONResponse({"status": "ok", "service": "polis-api"})
