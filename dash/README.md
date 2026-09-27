# Exosoma Dashboard — Service Layer + Admin & User UIs

A hard-locked FastAPI service layer consumed by two dependency-free dashboards:
an **admin/management** console and an **end-user** dashboard.

```
dash/
  backend/
    .env.example        # copy to .env with strong secrets
    requirements.txt    # pinned to the security-hardened set
    app/
      __init__.py
      config.py         # env-driven settings; FAILS at startup on missing secret
      security.py       # Argon2 + PyJWT (explicit algorithm allowlist)
      store.py          # in-memory reference store (swap for real DB)
      schemas.py        # strict pydantic validation
      main.py           # app wiring + lockdown middleware + role routes
  frontend/
    shared/api.js       # shared service-layer client (token in header only)
    admin/index.html    # admin dashboard
    user/index.html     # end-user dashboard
```

## Run it

```bash
# 1. Backend (venv already provisioned at dash/.venv, Python 3.12 + hardened deps)
cd ~/exosoma/dash/backend
cp .env.example .env        # then edit secrets
~/exosoma/dash/.venv/bin/python -m uvicorn app.main:create_app \
    --host 127.0.0.1 --port 8000 --factory &

# 2. Static frontend server
cd ~/exosoma/dash/frontend
~/exosoma/dash/.venv/bin/python -m http.server 5173 --bind 127.0.0.1 &

# 3. Open
#   Admin:  http://127.0.0.1:5173/admin/index.html   (admin@exosoma.io)
#   User:   http://127.0.0.1:5173/user/index.html     (user@exosoma.io)
```

## Endpoints

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET  | /health | none | health (locked headers + rate limit) |
| POST | /auth/login | none | issue JWT (email+password) |
| POST | /auth/refresh | none (valid refresh token) | rotate refresh token, mint new access token |
| POST | /auth/logout | any user | revoke all refresh tokens server-side |
| GET  | /me | any user | read own profile |
| PATCH| /me | any user | update own profile (name) |
| GET  | /users | admin | list users |
| GET  | /users/{id} | admin | one user |
| PATCH| /users/{id} | admin | edit a user (name/status/notes) |

## How it's locked down

- **Auth**: Argon2id password hashing (active `PasswordHasher` API); PyJWT ≥2.13
  with an **explicit algorithm allowlist** (HS256 only) — blocks the RS256→HS256
  confusion (CVE-2026-48526). Issuer/audience/expiry required. `/docs`, `/redoc`,
  and OpenAPI are disabled.
- **Authorization / IDOR**: routes are scoped by role from the token (`sub`), never
  by a client-supplied id. A user token cannot hit `/users`; even admin ids aren't
  reachable cross-role (verified: user → `/users` returns 401/insufficient role).
- **Transport**: CORS allowlist from env (never `*`); `allow_credentials` only for
  exact origins. Strict Host-header validation (rejects a `Host:` mismatch with 400
  before routing). Security headers (CSP, XFO, nosniff, HSTS, no-store, permissions).
- **Abuse**: in-memory per-IP+route rate limiter (hammering `/health` → 429 with
  `Retry-After`).
- **Secrets**: all from environment via pydantic-settings; the app refuses to start
  without a strong `JWT_SECRET` (no insecure default). Nothing secret is logged.
- **UI best practice**: token lives in memory + `sessionStorage` (cleared on tab
  close/401), sent as Bearer header only, never in the URL.

## Security-harden the pins (libraries-and-security.md)

- `cryptography` ≥49 (CVE-2026-69247/8/9) — confirmed 50.0.1 in venv.
- `PyJWT` ≥2.13 (CVE-2026-48525/6) — confirmed 2.14.0.
- `starlette` ≥1.1.0 (CVE-2026-48710/54283/48817) — confirmed 1.6.0.
- Argon2 over bcrypt; **never** pycrypto.

## Notes / next steps

- **Datastore**: SQLite (stdlib, transactional) at `backend/exosoma.db`, created and
  seeded on first run. Users + refresh tokens persisted across restarts. To move to
  Postgres, re-implement the methods in `app/store.py` (same interface).
- **Token rotation**: login issues a short-lived access token (15 min) + a longer
  opaque refresh token (30 days, stored as SHA-256). `/auth/refresh` rotates the
  refresh token (returns a new one; the old is dead). Reusing an already-rotated
  token is treated as theft — it revokes ALL of that user's tokens. `/auth/logout`
  revokes all refresh tokens server-side.
- **Security-harden the pins** (libraries-and-security.md): confirm with
  `pip-audit`/`npm audit` regularly.
- Serving the admin/user UIs over plain HTTP for local dev; terminate TLS in
  production (HSTS is already advertised).
