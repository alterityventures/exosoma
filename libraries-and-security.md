# Exosoma — Device & Core Library Landscape with Security Assessment

**Status:** Working draft v1
**Date:** 2026-09-12
**Scope:** Open/reverse-engineered SDKs for biometric INPUT and actuator OUTPUT
devices, plus best-practice core libraries (auth, security, networking, interfaces).
Every CVE listed is real and verified against NVD/GitHub advisories/CISA — nothing
fabricated; where no CVE exists, that is stated explicitly.

Purpose: this feeds the device-agnostic closed-loop codebase (SENSE → MODEL →
REGULATE) and the local entrainment mesh. The design constraints from
architecture.md stand throughout: standard local mesh, DTLS, data-minimization core.

---

## 1. The one headline finding

**CVE-2026-18844 — Pulsetto VNS (CVSS 8.1 HIGH, unauthenticated BLE hidden
commands, UNPATCHED by vendor).** The firmware accepts undisclosed BLE commands —
sent without authentication or encryption, never issued by the official app — that
can modify stimulation output and **disable electrical safety mechanisms**. An
attacker within BLE range can exploit this. Vendor did not respond to CISA
coordination (advisory ICSMA-26-223-02, Aug 2026).

**What this means for the closed-loop design:** any system that drives an actuator
must add its own security boundary (auth + encryption + input validation at the
controller, before the actuator) — OR choose an end-to-end-open device you control.
This directly validates the "controller boundary" decision in the architecture.

---

## 2. Biometric INPUT devices — SDKs & security

### Oura Ring
- **open_oura** (Th0rgal, Rust/Python, reverse-engineered, cloud-free): real-time
  PPG/HR/SpO2/sleep/accelerometer. Best for local-first, no-cloud.
- **python-ouraring / oura-ring**: official Cloud API (REST, batched, not real-time).
- **Security:** no documented CVE for the ring. (CVE-2020-9770 is an Apple BLE-stack
  flaw, not Oura's; BLESA reconnection-spoofing research is adjacent, not Oura.)

### Polar H10
- **polar-ble-sdk** (official, Java/Swift); **bleakheart, polar-python, blehrm**
  (community Python, real-time ECG/ACC/PPG via PMD).
- **Security:** no documented CVE. Academic MitM research exists on the legacy
  "Just Works" pairing — no CVE assigned.

### Empatica E4 / EmbracePlus
- **pyEmpatica, e4-python-server** (community Python, real-time via E4 Streaming
  Server or direct BLE). Official realtime lib is proprietary binary.
- **Security:** no documented CVE.

### Muse S Athena / Muse 2
- **BrainFlow 5.22+** added native MUSE_S_ANTHENA_BOARD (EEG 256Hz, ACC/GYRO 52Hz,
  optical/PPG/fNIRS 64Hz, real-time); **muselsl, muse-js** for earlier Muse.
- **Security:** **CVE-2023-49914 (Medium)** — Brain-Hack RF EEG-injection. NOTE: NVD
  lists Muse 2 only, NOT the Athena.

### OpenBCI
- **BrainFlow** (modern, multi-language); **OpenBCI_Python** (official but
  DEPRECATED); Node/Rust bindings.
- **Security:** no documented CVE. Academic findings (Brain-Hack RF injection, Argus
  ~300+ host-stack vulns incl. unencrypted BLE) are unassigned CVEs.

### eSense GSR
- Official commercial SDK (Kotlin/Swift/C#/.NET, FM-over-audio-jack, real-time);
  community **pyEDA** (generic EDA, offline). No reverse-engineered decoder found.
- **Security:** no documented CVE.

**Input-device summary:** only Muse 2 has a real CVE (CVE-2023-49914). The reverse-
engineered local-first option (open_oura) is aligned with the no-cloud,
data-minimization design.

---

## 3. Actuator OUTPUT devices — SDKs & security

### Pulsetto (tVNS) — OPEN (reverse-engineered), but ONE REAL CVE, UNPATCHED
- **PulseLibre** (React Native), **pulse-libre-desktop** (Python/Kivy, the original),
  **pulse-libre** (Flutter), **VGCtrl** (Web-Bluetooth/PWA) — all community
  reverse-engineered. Control intensity 1–9, on/off, channel (left/A, right/C,
  bilateral/D), battery. Real-time.
- **Protocol:** Nordic UART Service, ASCII newline commands, documented (see
  PULSETTO_PROTOCOL.md).
- **CVE-2026-18844 (CVSS 8.1 HIGH, unpatched)** — see section 1. Must add a
  controller security boundary if used.

### tVNS Technologies (tVNS-R research device)
- Official software is CLOSED (proprietary Manager/API/Triggerbox, research-access
  only). Community **tvnsrtools** (Python, HTTP to tVNS Manager, port 51523) —
  start/stop treatment/stimulation, real-time, includes a mock server.
- **Security:** no documented CVE.

### Nuropod (Parasym) — CLOSED
- No public SDK, no app required, 4-button controller only. **No wireless interface
  to attack.** No documented CVE.

### Apollo Neuro — CLOSED (mostly)
- Official "Apollo SDK / Apollo Inside" is closed, access-controlled B2B. No public
  reverse-engineere found. No documented CVE (wellness device, control-only BLE).

### EMDR bilateral devices
- **NeuroTek** — CLOSED, no public SDK (proprietary Virtual EMDR web platform).
- **mlehaptics** (lemonforest/ESP32-C6) — FULLY OPEN: hardware + firmware + Web-BLE
  PWA app, ESP-NOW for synchronized bilateral stimulation (~±100µs). **The
  end-to-end-open option** — you control the whole stack. No documented CVE.

**Actuator summary:** Pulsetto is the only open/reverse-engineered commercial VNS
with a documented CVE (and it's unpatched). mlehaptics is the clean, end-to-end-open
EMDR option. Nuropod/Apollo/NeuroTek are closed (no SDK or no public reverse-engine).

---

## 4. Core libraries — Auth, Security, Cryptography (Python/Node)

### JWT
- **PyJWT** (Py, active): use **≥2.13.0**. **CVE-2026-48526** (algorithm confusion,
  RS256→HS256 via JWK keys) and **CVE-2026-48525** (DoS, RFC 7797 base64 work
  amplifier), both fixed 2.13.0. Always pass `algorithms=[...]` explicitly.
- **jsonwebtoken** (Node): maintenance mode. Legacy CVEs CVE-2022-23539/23540/23541,
  CVE-2015-9235 (all fixed 9.0). Prefer **`jose`** (panva) for new Node: modern,
  audited, **CVE-2024-28176** (JWE decompression DoS, fixed 4.15.5/2.0.7).
- **fast-jwt** (Node): **CVE-2026-34950 (Critical, CVSS 9.1, auth bypass)** — whitespace
  defeats the RSA-key regex, HS256 forgery. Fixed 6.1.1. This "trim-before-match"
  bug recurs across JWT libs — normalize key strings.

### OAuth2 / OIDC
- **Authlib** (Py, active): run **≥1.7.1**. Real advisory stream: CVE-2024-37568
  (alg confusion), CVE-2025-59420 (`crit` header), CVE-2025-68158 (cache-state → Login
  CSRF/account takeover), GHSA-w8p2-r796-3vmq (open redirect on unsupported
  response_type). Use server-side session-tied state.

### WebAuthn / Passkeys
- **py_webauthn** (Py, active): no CVE on itself; v3.0.0 adds PQC. v2.5.1 pinned
  CVE-affected cryptography 43.0.3 — bumped 2.5.2. Keep latest (inherits
  cryptography/cbor2 risk).
- **@simplewebauthn/server** (Node, active): no CVE found (treat as "not verified
  vulnerable", not "proven clean").
- **Attestation guidance:** `none` + UV for broad consumer; direct MDS3 attestation
  only for high-value flows (admin/clinician). Direct attestation breaks synced
  cross-device passkeys.

### Crypto primitives
- **pynacl / libsodium** (Py, active): **CVE-2025-69277** (Medium, ed25519 point
  validity; fixed 1.6.2). Only matters for untrusted Ed25519 point data.
- **cryptography / Fernet** (Py, active): **PATCH TO ≥49.0.x** — 2026 cluster:
  **CVE-2026-69247** (Bleichenbacher oracle, PKCS7 decrypt), **CVE-2026-69248**
  (wildcard SAN escape), **CVE-2026-69249** (chain DoS). Plus CVE-2024-12797,
  CVE-2024-26130. Highest-priority to keep patched (everything depends on it).
- **Password hashing:** Argon2id preferred (memory-hard) over bcrypt. Use
  `argon2.PasswordHasher` (argon2-cffi) — NOT the deprecated
  `hash_password()/verify_password()`. **pycrypto is DEAD (Py2, unmaintained since
  2013) — never use it.**

### Tokens / sessions
- **ItsDangerous** (Pallets, Py): no direct CVE. Related **CVE-2025-47278 (Flask)**
  — fallback-key list reversed, fixed 3.1.1. Use distinct salts per context,
  `os.urandom()` keys, oldest→newest rotation.

### Device attestation
- py_webauthn / @simplewebauthn: assertion + UV broadly; direct MDS3 attestation
  selectively. Enforce signCount where available.

**Security/crypto summary:** the recurring theme is 2025–26 CVE clusters in core
libraries (cryptography, PyJWT, Authlib, fast-jwt). Pin to latest and run
`pip-audit`/`npm audit`/dependabot continuously.

---

## 5. Core libraries — Networking & Interfaces

### BLE
- **bleak** (Py, active, v3.x): no direct CVE (thin wrapper over OS stacks). Threat
  model is the wire protocol + device pairing. Recommended for Python host-side.
- **noble / @abandonware/noble** (Node): **archived July 2025, NOT recommended.**
  Migration: SimpleBLE (BUSL-1.1, non-commercial) or a native wrapper.
- **BLE GATT pairing weaknesses** (wire level, affects all): Just Works trivially
  MITM-able (no auth). **CVE-2022-25836** (passkey method confusion), CVE-2020-10134,
  CVE-2021-37577, CVE-2019-19194 (SweynTooth zero-LTK), **BLUFFS CVE-2023-24023**
  (session key downgrade). For actuation, prefer Numeric Comparison or app-layer
  DTLS on top (the architecture's choice is correct — link-layer pairing is the
  weak point).

### Local mesh / P2P
- **ESP-NOW** (C/ESP-IDF): **CVE-2024-42483** (replay attack — the anti-relay Random
  Value is bypassable) and **CVE-2025-52471** (integer underflow). Best practice:
  set explicit PMK/LMK and add app-layer integrity/replay counters. Default PMK if
  unset; multicast unencrypted.
- **Thread/Matter**: strong crypto by design, but the C++ SDK parser surface has
  unauth DoS: CVE-2025-56362/3/4. Keep connectedhomeip ≥1.4.2.
- **WebRTC**: large C++ surface with a steady stream of memory-safety bugs
  (CVE-2026-12466 critical heap overflow; CVE-2025-7657 UAF; CVE-2026-12461,
  CVE-2026-17951). For a lightweight local entrainment mesh, **prefer UDP
  multicast/DTLS or ESP-NOW** unless you need A/V.
- **UDP Multicast + DTLS (RFC 6347)**: no per-packet sender auth natively — add
  app-level signing or shared-key AEAD (ChaCha20-Poly1305) with monotonic sequence
  numbers for replay protection. **This is the architecture's chosen fit** and is
  sound.

### WebSocket / MQTT
- **ws** (Node): **CVE-2024-37890** (DoS, headers over maxHeadersCount, fixed
  8.17.1), plus CVE-2021-32640, CVE-2024-37890. Set `maxPayload`.
- **paho-mqtt** (Py): force TLS (`tls_set()`); MQTT is cleartext by default.
- **Mosquitto**: **CVE-2024-10525** (OOB in libmosquitto SUBACK, fixed 2.0.19).
  **NanoMQ**: **CVE-2026-25627** (OOB read <0.24.8). Paho-Go CVE-2025-10543.

### Serial / USB
- **pyserial**: stable 3.5, no known CVE; serial is unauthenticated plaintext —
  encrypt/authenticate above the wire if the mesh spans hostile code. Restrict
  device access (dialout group / udev).

### REST / HTTP frameworks
- **FastAPI/Starlette** (Py): **CVE-2026-54283** (form DoS, fixed 1.3.1),
  **CVE-2026-48710** (host-header auth bypass <1.0.1), **CVE-2026-48817**
  (HTTP method dispatch <1.1.0). Pin Starlette ≥1.1.0. Plus python-multipart
  **CVE-2024-24762** (ReDoS). Put auth at endpoint level, validate Host at edge.
- **Express** (Node): path-to-regexp ReDoS (CVE-2026-4867, 4926, 4923), body-parser
  **CVE-2026-12590**, multer DoS (CVE-2026-77037/77078/82333/77063), hbs
  CVE-2026-16231, morgan CVE-2026-15603. Never route on unvalidated user input; keep
  path-to-regexp ≥8.4, multer ≥2.3.0.
- **httpx** (Py): CVE-2021-41945 amended/revoked. SSRF is an app-side risk (blocks
  private/169.254.169.254, disable redirects on user URLs).

### WASM / WASI (untrusted mesh/device plugin sandbox)
- **wasmtime**: **CVE-2024-51745 (CVSS 10.0, Windows)** — fs sandbox bypass via
  device-name "COM¹/LPT⁰" → serial/USB access; **CVE-2026-47261** (TRUNCATE bypasses
  WRITE perm, sandbox escape). If untrusted code runs as WASM, grant least-privilege
  WASI (no preopens, no device access) and patch frequently.

**Networking summary:** the chosen DTLS-over-UDP-multicast mesh is sound. Avoid
BLE Just Works and default-PMK ESP-NOW for actuation; add app-layer replay
counters. bleak (Py) is the maintained BLE host lib; noble is archived. Pin all web
frameworks to current (Starlette ≥1.1.0, path-to-regexp ≥8.4, multer ≥2.3.0).

---

## 6. Consolidated recommendations for the Exosoma build

1. **Input devices:** open_oura (local-first, no-cloud) aligns with data-minimization;
   BrainFlow for Muse/OpenBCI. Add adapters emitting metric names (see closed-loop
   scaffold references).
2. **Output devices:** prefer **mlehaptics** (end-to-end open EMDR/vibration) for a
   clean surface; if using Pulsetto, wrap it behind an authenticated controller
   boundary — CVE-2026-18844 is real and unpatched.
3. **Local mesh:** DTLS-over-UDP-multicast with app-layer sequence numbers/signing.
   Avoid BLE Just Works and default-PMK ESP-NOW for anything that actuates.
4. **Security libs (pin to latest):** cryptography ≥49.0.x, PyJWT ≥2.13,
   Authlib ≥1.7.1, jose for new Node, argon2 PasswordHasher. Never pycrypto.
5. **Web/server:** Starlette ≥1.1.0, path-to-regexp ≥8.4, multer ≥2.3.0; validate
   Host at edge; block SSRF ranges; run pip-audit/npm audit continuously.
6. **Untrusted code:** sandbox in wasmtime with least-privilege WASI.

---

*Compiled from four parallel research sweeps (input SDKs, output SDKs, auth/security/
crypto, networking/interfaces). All CVEs verified against NVD/GitHub/CISA; none
fabricated. Treat "@simplewebauthn/server no CVE" as "not verified vulnerable".*
