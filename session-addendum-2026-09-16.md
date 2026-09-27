# EXOSOMA — Session Addendum: Hardware Proven, Phone Path Live (2026-09-16)

**Status:** Working session record
**Date:** 2026-09-16 (afternoon session)
**Scope:** H10 hardware bring-up, the phone capture path (Path 1), Hermes
portability/backup, security review follow-ons, Tailscale remote access.
Companion to review-2026-09-15.md (code review + P0 fixes) and
defsec-review-2026-09-16.md (passive security assessment).

---

## 1. Polar H10 hardware — PROVEN, with one strap caveat

**The app-free path works.** Both straps, direct from the Mac via bleak
(standard GATT Heart Rate Service 0x180D/0x2A37, no Polar app, no pairing,
no cloud — exactly the hardware-agnostic design intent):

- **Strap B (Polar H10 20C71E3B, 222CB02C-AB64-47E0-D69C-28F0C7972675):**
  fully proven. 39 clean HR notifications in 40s, HR 78-82 bpm, RR
  intervals present (`rr_present=True`), battery 100%. Streaming verified
  again mid-session via the Polar app on the second phone (see caveat).
- **Strap A (Polar H10 20C7003A, 3E944090-A2D8-AC6A-F9DB-74090B94D026):**
  from the MAC: connects, battery reads, then drops the link at 10-20s
  with zero HR notifications — five consecutive identical failures.
  BUT the same strap streamed fine to the second phone's Polar app, so
  NOT a hardware defect. Open question: A's Mac-side failure was likely
  electrode-placement confounded (most probes ran before placement was
  understood: pod centered below pecs, snug, moistened electrodes —
  H10 wear-detection refuses to stream without valid skin contact, and
  the "connect→battery-ok→drop" signature is exactly what contact-loss
  looks like). Re-probe A from the Mac with correct placement before
  any warranty action.
- **Phone pairing side effect:** the Polar app test bonded both straps to
  the second phone. For rig sessions, phone BT should be off (bonded
  apps can steal the strap mid-session). Factory reset of the pods
  clears bonds if interference appears.
- Wear truth learned: unworn H10s stop advertising entirely (deep sleep);
  they wake on valid skin contact. Over-the-heart placement: pod centered
  on chest, strap just below the pectorals, direct skin, snug, moistened.

**Mac-side stack fixed during bring-up:**
- `sense/h10.py`: missing `import asyncio` at module scope (crashed
  `_subscribe_loop` on real hardware — the synthetic transports never
  exercised it). Fixed.
- `run_loop.py --source h10` now honors `H10_A` env for address pinning.
- `tools/scan_h10s.py`: rssi moved to AdvertisementData API (bleak 3.x).
- New tools: `diag_h10.py` (connect+service dump), `probe_battery.py`,
  `probe_long.py` (60s streaming window), `probe_pmra.py` (Polar PMD
  probe — confirmed extended services need pairing/encryption; standard
  HR service does NOT, so the dyad loop is unaffected).

## 2. Path 1 — phone capture (strap → Web Bluetooth → tailnet → Mac): LIVE

The full hardware-agnostic capture path is built and verified end-to-end:

- **Backend (`dash/backend/app/ws_relay.py`):** JWT-authed WebSocket relay
  (`/ws/relay?token=...&role=device|viewer`). Dumb-pipe by design: frames
  in, fan-out to viewers, 600-frame rolling history, dead-socket pruning,
  `/ws/stats` observability. E2E tested (tools/test_ws_relay.py):
  login → device→viewer frame relay, history replay to late viewers,
  bad-token rejection at the door. ALL PASS.
- **Frontend (`testbed.js` → WB_H10):** Web Bluetooth adapter — device
  picker (namePrefix Polar H10), standard 0x2A37 parse (uint8/16 HR, RR
  in 1/1024s → ms), rolling 30-beat RMSSD, feeds the SAME MODEL pipeline
  as camera PPG (band/narrative/loop identical), relays raw
  `{type:"frame", device, ts, hr, rr_ms}` frames with auto-reconnect.
  First-frame diagnostic logs the raw GATT payload to the log panel.
- **Contract discipline held:** the phone computes nothing a central
  should — it parses the standard characteristic and forwards `rr_ms`,
  the same contract the Python adapters emit and tests pin. Any capture
  device (APK, ESP32 puck) speaks the same JSON to the same endpoint.
- **Live status from the phone:** HR/HRV/samples/state all confirmed
  showing correctly from the strap via Web Bluetooth. (The Polar app on
  the same phone also sees the strap — but the rig uses the browser, no
  app.) The final unverified hop: the ⇄ relay indicator (phone → Mac
  frames) — user hadn't logged in on the phone at last check; verify on
  next session.

**Display issue (open, low priority):** testbed layout overflows phone
width; survived one CSS fix round (inline min-widths on stat cells + .log
word-break added; responsive DPR-aware canvas backing). Still broken on
the phone — root cause unknown; debug properly via chrome://inspect
(USB debugging) rather than more blind CSS. Parked.

## 3. Remote access — Tailscale serve: LIVE

- Tailscale installed (cask) on the Mac, logged in; phone (both phones?
  second phone confirmed) on the tailnet as a node.
- `tailscale serve` (tailnet-only, NO funnel): `https://extetmporal.taild8a28f.ts.net/`
  → localhost:5177 (testbed), `/api` → localhost:8000 (backend + WS
  relay). Valid Let's Encrypt certs (tailscale cert). Serve+HTTPS
  enabled on the tailnet (one-time approval).
- **Why it matters:** Web Bluetooth requires a secure context — this is
  what unlocked the phone strap path; and the rig is now reachable from
  the phone over 4G, zero port-forwarding, zero public exposure.
- **Funnel deliberately NOT enabled** (public internet exposure; the
  backend is built for it but the decision is deferred until a demo
  actually needs it).
- **Serve proxy gotcha learned:** `tailscale serve --https=443 off` wipes
  the whole serve config (rebuilding both paths needed).

## 4. Testbed server: now supervised

The 5177 static server died silently between sessions (caused the 502
from the phone). Now a launchd LaunchAgent (`exosoma.testbed.plist` →
`~/bin/exo-testbed-server.sh`, POSIX sh): RunAtLoad + KeepAlive —
survives reboots and crashes. Log: ~/exosoma/backups/testbed-server.log.

## 5. Hermes portability + backup: DONE (built this session, see review-2026-09-15.md §P2 + this addendum)

- `exo-secure-backup.sh` (POSIX sh, ~/.hermes/scripts/ + ~/bin/):
  `hermes backup` → age-encrypt → verify decrypt roundtrip → local
  staging (keep 3) → Proton Drive folder copy (keep 7). age keypair at
  ~/.config/exo-backup/; **private key in Proton Pass (done), stick copy
  pending purchase.**
- Daily cron `hermes-secure-backup-daily` (06:00 AEST, no-agent script
  mode) — live, manual-trigger verified end-to-end.
- Proton Drive FileProvider confirmed syncing (user verified phone-side
  visibility of hermes-secure-backups/).
- POSIX compliance now the standing rule for scripts in this repo.

## 6. Hermes phone interface: Telegram — LIVE (2 phones)

- Bot: @tfl_hermes_bot. Gateway (launchd-supervised) connected, polling
  mode, 60 commands registered.
- Allowlist: both phone user IDs (8680837770, 8262003656 — second added
  after it was correctly blocked first). Unknown users are rejected —
  security working as designed.
- Flakiness root-caused: (a) ProtonVPN tunnel churn dropping the
  long-poll (adapter self-heals ~30s; bursts at 10:46, 11:40-11:45);
  split tunneling can't fix this on macOS (app-only, no IP ranges);
  (b) one 2274s response = interrupt-recursion queueing (user sent
  follow-ups while a run was in flight) — messages queue, not drop.
- Lessons: bot tokens are the only paste-in-chat-safe secret; the real
  BotFather is exactly @BotFather (verified badge) — search results are
  full of impersonators; open via t.me/BotFather directly.

## 7. Defsec follow-ons (from defsec-review-2026-09-16.md)

- Tailscale itself was installed AFTER the defsec review — note for the
  next review: new always-on network component (WireGuard, tailnet-
  scoped, no public exposure; serve is tailnet-only).
- The lappy-as-gateway state recipe: AC + `sudo pmset -c sleep 0` (user
  ran it) + lid closed = always-on bot; travel = bot sleeps with the
  machine, Telegram queues and processes on wake.

## 8. Open items (parked in priority order)

1. **Relay hop verify:** log in on phone testbed → confirm ⇄ + frames at
   /api/ws/stats (last unverified Path-1 hop).
2. **Strap A re-probe from Mac** with correct placement (contact
   confound ruled out → then it's CoreBluetooth/firmware; try OS-level
   pairing as workaround; warranty swap as last resort).
3. **Testbed mobile-layout debug** via chrome://inspect — stop shipping
   blind CSS.
4. **Stick:** buy → APFS-encrypted format → `exo-secure-backup.sh --mount`
   + offline age-key copy.
5. **`--restore` dry-run test** of the backup archive (into a scratch
   profile) — the one untested leg of portability.
6. **ESP32 capture puck** — parked (review-2026-09-15.md P2 note exists).
7. **First real dyad session** (300s, both straps, labeled) once A is
   sorted — the review-2026-09-15.md runbook stands.
8. Entrainment messaging reframe (parked from doc pass) and the trust
   conversations (wider-path-review.md move 2).

---

*Everything above was verified by execution this session except where
explicitly marked open. Artifacts: tools/diag_h10.py, probe_battery.py,
probe_long.py, probe_pmra.py, test_ws_relay.py; app/ws_relay.py;
WB_H10 in testbed.js; exosoma.testbed.plist; exo-secure-backup.sh.*

---

# ADDENDUM 2 — Muse bring-up day (2026-09-20)

**Hardware arrived:** Muse 2 headband, VITURE Pro 2 glasses, Shokz OpenRun Air 2.
**Data-sovereignty rule stated by founder (verbatim intent):** "obvs all data and
processing needs to be ours - local, secure, transparent" — consolidated in
conversation as the unified rule subsuming local-first/secure/transparent; it is
why no vendor app was installed for ANY device.

## Muse 2 — PROVEN (the day's work)

- **Protocol discovery:** the headband speaks the CLASSIC 273e GATT family
  (273e0001-...4c4d-454d-... base), NOT the old 27xx layout in the original
  docs. 17 characteristics; control char is write-WITHOUT-response + notify.
- **muselsl rejected:** its gatt backend needs Linux bluez; bluemuse is
  Windows. On macOS the whole package is unusable → we built our own.
- **LSL rejected (important finding):** pylsl push→pull is DEAD on this
  machine even in-process (pylsl 1.16 and 1.18 both; liblsl's transport vs
  macOS 26 firewall/mesh). Streams resolve but zero samples deliver.
- **Replacement: tools/muse_tcp_bridge.py** — bleak/CoreBluetooth →
  Classic-273e parser → JSON lines on loopback TCP 127.0.0.1:8845 with
  consumer fan-out. MORE local-first than LSL (no UDP mesh, no firewall
  surface, zero deps). Protocol facts baked in: halt→subscribe→resume
  startup; EEG = 12-bit BE packed, 12 samples/pkt, chars 0003-0006
  (TP9/AF7/AF8/TP10) at 256 Hz, 0.48828125 µV/LSB; PPG = 000f-0011 at
  64 Hz; ACC = 000a at 52 Hz; telemetry = 000b (battery).
- **sense/muse.py rewritten:** LSL transport → TCP bridge client (same
  DSP: Butterworth+find_peaks HR/HRV from PPG, Welch PSD band powers
  from EEG; rolling 4s EEG epoch; deque fix).
- **Verified live (12s probe):** PPG → 55 beats → HR 109.7 bpm; EEG →
  delta 6062 / theta 1028 / alpha 709 / beta 1035 from 3072 rows (exactly
  12s × 256 Hz); run_loop classified 38 settled estimates in 60s.
- **Battery:** ~30-52% during session; paused deliberately before death;
  headband now charging. Known: Muse battery is ~10h spec; plan sessions
  around charge state.
- **Honest flags:** forehead PPG is noisier than H10 chest strap (H10
  remains HR ground truth); EEG DC offset (~-785 µV) is normal raw,
  filtered by DSP — band powers are relative, right for calibration
  targets (baseline vs meditation), not absolute clinical claims.

## Not yet done (next Muse session)
- First labeled session: baseline rest → compassion sit → optional
  beat-pairs A/B (the Lutz/Davidson calibration target, research-precis
  §5.3) — run when battery is full.
- run_loop currently prints state counts but session persistence for
  muse source untested end-to-end (store side).
- PPG channel alignment: bridge pushes [v,0,0] single-channel rows;
  multi-channel PPG alignment can be refined when HR quality demands it.

## Glasses + headphones
- VITURE Pro 2: DP-alt-mode display, zero app needed (unboxed, not yet
  tested against the testbed — next).
- Shokz OpenRun Air 2: pairs as standard BT audio (unboxed, not yet
  used in a session).

## Disk cleanup (same day, earlier)
- 99.7GB freed (takeout dupes + cloud-verified archives deleted);
  three archives staged in Proton mirror for upload (paused for
  bandwidth by founder); ForensicsEvidence extracted folder retained
  until zip upload confirms. Disk: 5.9GB → ~100GB free.
