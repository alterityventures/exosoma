"""Exosoma dash — security primitives.

Password hashing (Argon2) and JWT issuance/verification using the *hardened*
patterns from libraries-and-security.md:
  * Argon2 PasswordHasher (memory-hard, not bcrypt);
  * PyJWT with an EXPLICIT algorithm allowlist (never rely on the "none"
    default); asymmetric/HMAC confusion is blocked by allowing only HS256 here;
  * role-scoped tokens (sub, role, scope) so a token can only ever authorize
    what it was minted for.
"""
from __future__ import annotations

import time
from typing import Optional

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from .config import get_settings

_ph = PasswordHasher()


# --------------------------------------------------------------------------- #
# Passwords
# --------------------------------------------------------------------------- #
def hash_password(plain: str) -> str:
    return _ph.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Return True iff `plain` matches `hashed`. Never raises on mismatch —
    an auth failure must be a clean 401, not a 500."""
    try:
        return _ph.verify(hashed, plain)
    except (VerifyMismatchError, InvalidHashError):
        return False


# --------------------------------------------------------------------------- #
# Tokens
# --------------------------------------------------------------------------- #
def _secret() -> str:
    return get_settings().jwt_secret


def create_access_token(subject: str, role: str) -> str:
    settings = get_settings()
    now = int(time.time())
    payload = {
        "sub": subject,          # stable subject id (email in the reference store)
        "role": role,            # "admin" | "user"
        "iat": now,
        "exp": now + settings.access_token_ttl_minutes * 60,
        "iss": "exosoma.dash",
        "aud": "exosoma.dash.clients",
    }
    return jwt.encode(payload, _secret(), algorithm=settings.jwt_algorithm)


class AuthError(Exception):
    """Raised when a token is missing/invalid/expired."""


def decode_token(token: str) -> dict:
    """Verifies the token against an EXPLICIT algorithm + issuer + audience.
    Raises AuthError on any failure; never returns a partially-valid token."""
    settings = get_settings()
    try:
        return jwt.decode(
            token,
            _secret(),
            algorithms=[settings.jwt_algorithm],          # pin the family
            issuer=payload_issuer(),
            audience="exosoma.dash.clients",
            options={
                "require": ["exp", "iat", "sub", "role"],
                "verify_signature": True,
            },
        )
    except jwt.PyJWTError as e:                            # any verify failure
        raise AuthError("invalid or expired token") from e


def payload_issuer() -> str:
    return "exosoma.dash"


# --------------------------------------------------------------------------- #
# Role helpers
# --------------------------------------------------------------------------- #
ROLE_ADMIN = "admin"
ROLE_FACILITATOR = "facilitator"
ROLE_USER = "user"


def require_role(decoded: dict, allowed: tuple[str, ...]) -> None:
    """Ensure the decoded token's role is in the allowlist, else AuthError."""
    role = decoded.get("role")
    if role not in allowed:
        raise AuthError("insufficient role")
