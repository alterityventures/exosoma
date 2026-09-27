"""Exosoma dash — service layer.

A hard-locked FastAPI service exposing a small API consumed by the admin and
end-user dashboards. Security posture (see libraries-and-security.md):

  * Auth        - Argon2id password hashing (argon2 PasswordHasher, not the
                  deprecated legacy fns) + PyJWT >=2.13 access tokens with an
                  EXPLICIT algorithm allowlist (blocks RS256->HS256 confusion).
  * Scoping     - role-based access (admin vs user); a user can only read/write
                  their OWN resource (IDOR-safe by construction).
  * Transport   - CORS allowlisted from env (never '*'), security headers,
                  Strict Host validation, generic errors (no internal leak).
  * Rate limit  - simple in-memory per-IP+route limiter.
  * Validation  - strict pydantic models (valid email, bounded strings).
  * Secrets     - all secrets come from the environment via pydantic-settings;
                  nothing hardcoded, nothing logged.

This reference service uses an in-memory store seeded from env so it runs with
zero external deps. Swap `users` for a real datastore behind the same interface
without touching routes.
"""
