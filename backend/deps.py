"""Dependensi bersama: session_id anonim dari header X-Session-Id."""
import uuid

from fastapi import Header, HTTPException


def session_id(x_session_id: str = Header(..., description="UUID anonim yang dibuat peramban")) -> str:
    try:
        return str(uuid.UUID(x_session_id))
    except ValueError:
        raise HTTPException(400, "Header X-Session-Id harus berupa UUID")
