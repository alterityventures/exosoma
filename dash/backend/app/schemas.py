"""Exosoma dash — pydantic schemas.

Strict inbound validation (pydantic v2). Every field is bounded and validated
before it touches the store, so the service layer rejects malformed input early.
"""
from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field, field_validator


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=256)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"
    role: str
    expires_in: int           # seconds (access token)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(..., min_length=16)


class MessageResponse(BaseModel):
    detail: str


class UserView(BaseModel):
    id: str
    email: EmailStr
    name: str = Field(..., max_length=120)
    role: str
    status: str = Field(..., pattern=r"^(active|inactive)$")
    hrv: float = Field(..., ge=0, le=200)
    eda: float = Field(..., ge=0, le=20)
    hr: float = Field(..., ge=0, le=250)


class UserListResponse(BaseModel):
    users: list[UserView]
    total: int


class UserUpdate(BaseModel):
    """Fields an end-user may update about themselves; or an admin editing a
    user. All optional; only provided fields change."""
    name: str | None = Field(default=None, max_length=120)
    status: str | None = Field(default=None, pattern=r"^(active|inactive)$")
    hrv: float | None = Field(default=None, ge=0, le=200)
    eda: float | None = Field(default=None, ge=0, le=20)
    hr: float | None = Field(default=None, ge=0, le=250)
    notes: str | None = Field(default=None, max_length=2000)


class SelfUpdate(UserUpdate):
    """End-users may not change their own role/status/notes via this path —
    those are admin concerns."""


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str


# --------------------------------------------------------------------------- #
# Phone testbed session ingest
# --------------------------------------------------------------------------- #
class PhoneFrame(BaseModel):
    """One HR/HRV sample from the phone testbed (finger-on-camera PPG)."""
    ts: float = Field(..., ge=0)
    hr: float | None = Field(default=None, ge=0, le=250)
    hrv_rmssd: float | None = Field(default=None, ge=0, le=200)


class PhoneSession(BaseModel):
    """A labeled test session from the phone testbed."""
    started_at: float = Field(..., ge=0)
    ended_at: float = Field(..., ge=0)
    source: str = Field(default="phone-testbed", max_length=40)
    frames: list[PhoneFrame] = Field(default_factory=list, max_length=200_000)
    band: str = Field(default="settled", pattern=r"^(settled|activated|dysregulated|entrained)$")
    narrative: str = Field(default="", max_length=2000)
    self_report: str = Field(default="", max_length=2000)


class PhoneSessionResponse(BaseModel):
    session_id: str
    detail: str = "saved"
