"""Exosoma dash — FastAPI application wiring.

Hard-locks the service layer:
  * Strict Host validation (rejects Host-header attacks from a proxied path).
  * Security headers middleware.
  * Generic error handler (no internal detail leaked to clients).
  * Simple in-memory rate limiter.
  * Role-scoped route dependencies (admin vs user; user routes are IDOR-safe by
    resolving `sub` from the token, never from a client-supplied id).
"""
from __future__ import annotations

import time
from collections import defaultdict, deque
from typing import Deque

from fastapi import (
    Depends,
    FastAPI,
    Header,
    HTTPException,
    Request,
    status,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import get_settings
from . import schemas
from .security import (
    AuthError,
    ROLE_ADMIN,
    ROLE_FACILITATOR,
    ROLE_USER,
    create_access_token,
    decode_token,
    require_role,
    verify_password,
)
from .store import get_store
from .schemas import TokenResponse, RefreshRequest, MessageResponse
from .ws_relay import router as ws_router

APP_VERSION = "0.1.0"


def _security_headers() -> dict[str, str]:
    return {
        # Lock down browser behaviors.
        "Content-Security-Policy": (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "   # allow inline styles in the simple dashboards
            "img-src 'self' data:; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "frame-ancestors 'none'; "
            "form-action 'self'"
        ),
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "no-referrer",
        "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
        "Cache-Control": "no-store",     # keep auth responses out of shared caches
    }


def _matches_host_allowed(host_header: str) -> bool:
    """Allow a configurable set of hosts. Strip port; lowercase. If the env
    allows only an empty list, we reject all hosts (fail closed)."""
    allowed = get_settings().allowed_host_list
    if not allowed:
        return False
    hostname = host_header.split(":", 1)[0].strip().lower()
    return hostname in allowed


class RateLimiter:
    def __init__(self, per_minute: int) -> None:
        self.per_minute = per_minute
        self._hits: dict[str, Deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = time.time()
        window = self._hits[key]
        while window and window[0] < now - 60.0:
            window.popleft()
        if len(window) >= self.per_minute:
            return False
        window.append(now)
        return True


_limiter: RateLimiter | None = None


def get_limiter() -> RateLimiter:
    global _limiter
    if _limiter is None:
        _limiter = RateLimiter(get_settings().rate_limit_per_minute)
    return _limiter


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Exosoma Dash API",
        version=APP_VERSION,
        docs_url=None,      # hard-lock: no public schema/docs surface
        redoc_url=None,
        openapi_url=None,
    )

    # -- CORS: allow ONLY exact origins from env (never "*").
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )

    # -- Hard-lock request handling ------------------------------------ #
    @app.middleware("http")
    async def lockdown(request: Request, call_next):
        # 1) Strict Host check.
        host = request.headers.get("host", "")
        if not _matches_host_allowed(host):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"detail": "invalid Host"},
                headers=_security_headers(),
            )

        # 2) Rate limit per IP+path.
        ip = request.client.host if request.client else "unknown"
        if not get_limiter().allow(f"{ip}:{request.url.path}"):
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "rate limit exceeded"},
                headers={**_security_headers(), "Retry-After": "60"},
            )

        # 3) Run the request; never leak internals on unhandled errors.
        try:
            response = await call_next(request)
        except Exception:  # noqa: BLE001 - top-level boundary
            response = JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={"detail": "internal error"},
            )

        # 4) Attach security headers to every response.
        for k, v in _security_headers().items():
            response.headers.setdefault(k, v)
        return response

    # -- Error handler: hide internals from a bad token ------------------ #
    @app.exception_handler(AuthError)
    async def auth_error_handler(request: Request, exc: AuthError):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"detail": str(exc)},
            headers={"WWW-Authenticate": "Bearer"},
        )

    # -- Dependencies --------------------------------------------------- #
    def get_current_user(
        authorization: str | None = Header(default=None),
    ) -> dict:
        if not authorization or not authorization.lower().startswith("bearer "):
            raise AuthError("missing bearer token")
        token = authorization[7:].strip()
        try:
            decoded = decode_token(token)
        except AuthError as e:
            raise AuthError(str(e)) from e
        require_role(decoded, (ROLE_ADMIN, ROLE_FACILITATOR, ROLE_USER))
        return decoded

    def get_current_facilitator(
        user: dict = Depends(get_current_user),
    ) -> dict:
        require_role(user, (ROLE_ADMIN, ROLE_FACILITATOR))
        return user

    def get_current_admin(
        user: dict = Depends(get_current_user),
    ) -> dict:
        require_role(user, (ROLE_ADMIN,))
        return user

    # ------------------------------------------------------------------ #
    # /health — public, but locked headers/rate-limited
    # ------------------------------------------------------------------ #
    @app.get("/health", response_model=schemas.HealthResponse)
    async def health():
        return {"status": "ok", "version": APP_VERSION}

    # ------------------------------------------------------------------ #
    # /auth/login
    # ------------------------------------------------------------------ #
    @app.post("/auth/login", response_model=schemas.TokenResponse)
    async def login(body: schemas.LoginRequest):
        store = get_store()
        user = store.find_by_email(body.email)
        if user is None or not verify_password(body.password, user.get("password_hash", "")):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="invalid credentials",
            )
        if user.get("status") == "inactive":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="account inactive",
            )
        token = create_access_token(user["email"], user["role"])
        refresh = store.issue_refresh(user["id"], settings.refresh_token_ttl_days)
        return schemas.TokenResponse(
            access_token=token,
            refresh_token=refresh,
            role=user["role"],
            expires_in=settings.access_token_ttl_minutes * 60,
        )

    @app.post("/auth/refresh", response_model=schemas.TokenResponse)
    async def refresh(body: schemas.RefreshRequest):
        store = get_store()
        rotated = store.rotate_refresh(body.refresh_token, settings.refresh_token_ttl_days)
        if rotated is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="invalid or reused refresh token",
            )
        user = store.get(rotated["user_id"])
        if user is None or user.get("status") == "inactive":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="account unavailable",
            )
        access = create_access_token(user["email"], user["role"])
        return schemas.TokenResponse(
            access_token=access,
            refresh_token=rotated["token"],       # rotated: old one is dead
            role=user["role"],
            expires_in=settings.access_token_ttl_minutes * 60,
        )

    @app.post("/auth/logout", response_model=schemas.MessageResponse)
    async def logout(decoded: dict = Depends(get_current_user)):
        """Revoke all refresh tokens for the caller (server-side sign-out)."""
        store = get_store()
        user = store.find_by_email(decoded["sub"].lower())
        if user is not None:
            store.revoke_all_for_user(user["id"])
        return {"detail": "logged out"}

    # ------------------------------------------------------------------ #
    # /me — any authenticated user reads/writes their OWN profile
    # ------------------------------------------------------------------ #
    @app.get("/me", response_model=schemas.UserView)
    async def read_me(decoded: dict = Depends(get_current_user)):
        store = get_store()
        user = store.find_by_email(decoded["sub"].lower())
        if user is None:
            raise HTTPException(status_code=404, detail="not found")
        return _to_view(user)

    @app.patch("/me", response_model=schemas.UserView)
    async def update_me(
        body: schemas.SelfUpdate,
        decoded: dict = Depends(get_current_user),
    ):
        store = get_store()
        user = store.find_by_email(decoded["sub"].lower())
        if user is None:
            raise HTTPException(status_code=404, detail="not found")
        updated = store.update_user(user["id"], body.model_dump(exclude_unset=True))
        return _to_view(updated)

    # ------------------------------------------------------------------ #
    # /sessions — label, review, and export sessions (unified training set)
    # ------------------------------------------------------------------ #
    @app.post("/sessions", response_model=schemas.PhoneSessionResponse)
    async def save_session(
        body: schemas.PhoneSession,
        decoded: dict = Depends(get_current_user),
        request: Request = None,
    ):
        store = get_store()
        user = store.find_by_email(decoded["sub"].lower())
        if user is None:
            raise HTTPException(status_code=404, detail="not found")
        import json
        session_id = f"{user['id']}-{int(time.time()*1000)}"
        store.save_phone_session(
            session_id, user["id"], body.source,
            body.started_at, body.ended_at, body.band,
            body.narrative, body.self_report,
            json.dumps([f.model_dump() for f in body.frames]),
        )
        return schemas.PhoneSessionResponse(session_id=session_id)

    @app.get("/sessions", response_model=schemas.SessionListResponse)
    async def list_sessions(
        limit: int = 100,
        decoded: dict = Depends(get_current_user),
    ):
        """End-users see only their own sessions; facilitators and admins see all."""
        store = get_store()
        user = store.find_by_email(decoded["sub"].lower())
        if user is None:
            raise HTTPException(status_code=404, detail="not found")
        scope_uid = None if decoded.get("role") in (ROLE_ADMIN, ROLE_FACILITATOR) else user["id"]
        rows = store.list_phone_sessions(user_id=scope_uid, limit=limit)
        return schemas.SessionListResponse(
            sessions=[schemas.SessionSummary(**r) for r in rows],
            total=len(rows),
        )

    @app.get("/sessions/export", response_model=schemas.CanonicalExportResponse)
    async def export_sessions(decoded: dict = Depends(get_current_user)):
        """Export sessions in canonical v1 format compatible with SessionStore."""
        store = get_store()
        user = store.find_by_email(decoded["sub"].lower())
        if user is None:
            raise HTTPException(status_code=404, detail="not found")
        scope_uid = None if decoded.get("role") in (ROLE_ADMIN, ROLE_FACILITATOR) else user["id"]
        records = store.export_canonical_sessions(user_id=scope_uid)
        return schemas.CanonicalExportResponse(
            schema_version=1,
            sessions=records,
            total=len(records),
        )

    # ------------------------------------------------------------------ #
    # /safety/override — facilitator/admin control over the loop
    # ------------------------------------------------------------------ #
    @app.get("/safety/override", response_model=schemas.SafetyOverrideView)
    async def get_safety_override(decoded: dict = Depends(get_current_user)):
        return schemas.SafetyOverrideView(**get_store().get_safety_override())

    @app.put("/safety/override", response_model=schemas.SafetyOverrideView)
    async def put_safety_override(
        body: schemas.SafetyOverrideUpdate,
        decoded: dict = Depends(get_current_facilitator),
    ):
        try:
            mods = body.validated_modalities()
        except ValueError as e:
            raise HTTPException(status_code=422, detail=str(e)) from e
        updated = get_store().set_safety_override(
            halted=body.halted,
            halt_reason=body.halt_reason,
            max_intensity=body.max_intensity,
            allowed_modalities=mods,
            updated_by=decoded["sub"].lower(),
        )
        return schemas.SafetyOverrideView(**updated)

    # ------------------------------------------------------------------ #
    # /users — admin only
    # ------------------------------------------------------------------ #
    @app.get("/users", response_model=schemas.UserListResponse)
    async def list_users(decoded: dict = Depends(get_current_admin)):
        store = get_store()
        users = store.list_users()
        return schemas.UserListResponse(
            users=[_to_view(u) for u in users],
            total=len(users),
        )

    @app.patch("/users/{user_id}", response_model=schemas.UserView)
    async def update_user(
        user_id: str,
        body: schemas.UserUpdate,
        decoded: dict = Depends(get_current_admin),
    ):
        store = get_store()
        user = store.get(user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="not found")
        updated = store.update_user(
            user_id, body.model_dump(exclude_unset=True), allow_role=True
        )
        return _to_view(updated)

    @app.get("/users/{user_id}", response_model=schemas.UserView)
    async def get_user(user_id: str, decoded: dict = Depends(get_current_admin)):
        store = get_store()
        user = store.get(user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="not found")
        return _to_view(user)

    # WS relay: capture devices + viewers (token in query string; the WS
    # upgrade itself skips the http lockdown middleware by design, so the
    # relay authenticates in-handler and rate-limits itself via history caps)
    app.include_router(ws_router)

    return app


# -- helpers ---------------------------------------------------------------- #
def _to_view(u: dict) -> schemas.UserView:
    return schemas.UserView(
        id=u["id"],
        email=u["email"],
        name=u["name"],
        role=u["role"],
        status=u["status"],
        hrv=u["hrv"],
        eda=u["eda"],
        hr=u["hr"],
    )
