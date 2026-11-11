"""Exosoma dash — pydantic schemas.

Strict inbound validation (pydantic v2). Every field is bounded and validated
before it touches the store, so the service layer rejects malformed input early.
"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, EmailStr, Field

_VALID_MODALITIES = {
    "breath", "movement", "electrical_tvns", "vibrotactile", "vibro_breath",
    "visual_bilateral", "auditory", "auditory_entrainment", "tacs", "haptic", "none",
}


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
    """Fields an admin may update on a user. All optional; only provided fields change."""
    name: str | None = Field(default=None, max_length=120)
    role: str | None = Field(default=None, pattern=r"^(admin|facilitator|user)$")
    status: str | None = Field(default=None, pattern=r"^(active|inactive)$")
    hrv: float | None = Field(default=None, ge=0, le=200)
    eda: float | None = Field(default=None, ge=0, le=20)
    hr: float | None = Field(default=None, ge=0, le=250)
    notes: str | None = Field(default=None, max_length=2000)


class SelfUpdate(BaseModel):
    """End-users may not change their own role/status/notes via this path —
    those are admin concerns."""
    name: str | None = Field(default=None, max_length=120)
    hrv: float | None = Field(default=None, ge=0, le=200)
    eda: float | None = Field(default=None, ge=0, le=20)
    hr: float | None = Field(default=None, ge=0, le=250)


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str


# --------------------------------------------------------------------------- #
# Phone testbed session ingest & unified review/export
# --------------------------------------------------------------------------- #
class PhoneFrame(BaseModel):
    """One HR/HRV sample from the phone testbed (finger-on-camera PPG or BLE)."""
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


class SessionSummary(BaseModel):
    id: str
    user_id: str | None = None
    source: str
    started_at: float
    ended_at: float
    band: str
    narrative: str
    self_report: str
    frame_count: int


class SessionListResponse(BaseModel):
    sessions: list[SessionSummary]
    total: int


class CanonicalExportResponse(BaseModel):
    schema_version: int = 1
    sessions: list[dict[str, Any]]
    total: int


# --------------------------------------------------------------------------- #
# Facilitator SafetyGate override
# --------------------------------------------------------------------------- #
class SafetyOverrideUpdate(BaseModel):
    halted: bool = False
    halt_reason: str = Field(default="", max_length=200)
    max_intensity: float | None = Field(default=None, ge=0.0, le=1.0)
    allowed_modalities: list[str] | None = Field(default=None, max_length=20)

    def validated_modalities(self) -> list[str] | None:
        if self.allowed_modalities is None:
            return None
        bad = [m for m in self.allowed_modalities if m not in _VALID_MODALITIES]
        if bad:
            raise ValueError(f"unknown modalities: {bad}")
        return list(dict.fromkeys(self.allowed_modalities))


class SafetyOverrideView(BaseModel):
    halted: bool
    halt_reason: str
    max_intensity: float | None = None
    allowed_modalities: list[str] | None = None
    updated_by: str | None = None
    updated_at: float
