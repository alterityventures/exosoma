"""Exosoma dash — configuration.

Every secret comes from the environment (via pydantic-settings). Nothing is
hardcoded. In production these must be set; we fail loudly at startup if a
required secret is missing (no silent insecure defaults).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # -- identity --------------------------------------------------------- #
    # REQUIRED at runtime. There is no default JWT secret — forgetting to set
    # one must fail startup, not run insecure.
    jwt_secret: str = Field(..., min_length=32, description="HMAC secret for access tokens (>=32 chars)")
    admin_name: str = "admin"
    admin_email: str = Field(..., description="Admin bootstrap login email")
    admin_password: str = Field(..., min_length=12, description="Admin bootstrap password (>=12 chars)")

    # Seeded end-user account (datastore bootstrap).
    user_name: str = "user"
    user_email: str = Field(..., description="End-user bootstrap login email")
    user_password: str = Field(..., min_length=12, description="End-user bootstrap password (>=12 chars)")

    # -- runtime ---------------------------------------------------------- #
    host: str = "127.0.0.1"
    port: int = 8000

    access_token_ttl_minutes: int = 15          # short-lived access
    refresh_token_ttl_days: int = 30             # longer-lived, revocable refresh
    # Explicitly allow ONLY one algorithm. If you ever add a second, never mix
    # HMAC and asymmetric in the same verification path (CVE-2026-48526).
    jwt_algorithm: str = "HS256"

    # -- datastore -------------------------------------------------------- #
    # SQLite file. In-proc default under the backend dir; overridable in production.
    database_url: str = "sqlite:///exosoma.db"

    # CORS: comma-separated exact origins. We NEVER use "*" with credentials.
    cors_origins: str = ("http://localhost:5173,http://127.0.0.1:5173,"
                         "http://localhost:5174,http://127.0.0.1:5174,"
                         "http://localhost:5177,http://127.0.0.1:5177,"
                         "http://192.168.1.165:5177,http://10.1.0.165:5177")

    # Rate limiting (per-IP+route window).
    rate_limit_per_minute: int = 120

    # -- validation of allowed hosts -------------------------------------- #
    allowed_hosts: str = "localhost,127.0.0.1"

    @field_validator("jwt_secret")
    @classmethod
    def _secret_len(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError("jwt_secret must be at least 32 characters")
        return v

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def allowed_host_list(self) -> list[str]:
        return [h.strip().lower() for h in self.allowed_hosts.split(",") if h.strip()]

    @property
    def sqlite_path(self) -> str:
        """Resolve 'sqlite:///foo.db' to an absolute path under the backend dir."""
        raw = self.database_url
        if raw.startswith("sqlite:///"):
            rel = raw[len("sqlite:///"):]
            return str((Path(__file__).resolve().parent.parent / rel).resolve())
        raise ValueError(f"unsupported database_url: {raw}")


@lru_cache
def get_settings() -> Settings:
    return Settings()
