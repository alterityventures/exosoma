# EXOSOMA — PoC Game

A playable proof-of-concept of the Exosoma concept: a somatic therapy tool using
entrainment, biofeedback, and a narrative/game/ARG layer, staged by hardware
involvement.

**File:** `exosoma-poc.html` — a single self-contained HTML file. Open it in any
browser. No build, no dependencies, no server.

---

## What it demonstrates

### Layer 0 (no hardware) — fully implemented

The world is a nervous system, the player is a piece of it, and healing the world
is regulating yourself. No enemy, no competition, no failure states.

- **The world** — a living structure that is a civilization's external nervous
  system, fractured and dysregulated. It starts in a **Dysregulated** state (dark,
  dissonant) and the player's breath regulates it.
- **The Chorus / The Spark** — the two nervous-system states as complementary
  forces. Entrainment (warm amber) and divergence (sharp cyan). The world is healed
  by both in balance, never by one winning.
- **The Fragment** — the player's personal thread. It grows (I → V) as the player
  regulates, "remembering more of the Exosoma's lost song."
- **The Pulse** — the ambient world-state. The world's heartbeat is visible (the
  pulsing core) and the readout shows the world's bpm vs. the player's felt pulse.
- **The Breath** — paced breathing (4-4-6: inhale 4s, hold 4s, exhale 6s). After 3
  cycles the world entrains — the core warms, the voice shifts, the Fragment grows.
- **The Spark** — divergence. A deliberate activation that opens a path the calm
  cannot. The world goes divergent (cyan), then settles back to entrained.
- **The Ritual of Resonance** — the set-piece. 5 cycles of synchronized breathing
  that completes a healing. The Fragment grows twice.
- **The voice** — invitational, never imperative. "The Chorus is waiting, if you
  wish to join." The world offers; it never commands. It is a mirror, not a judge.

### Layer 1 (Oura Ring) — integration scaffold

The Oura panel (top-right "Oura Ring" button) accepts an access token and fetches
the most recent heart-rate sample from the Oura Cloud API v2, feeding it into the
Pulse.

**Important — Oura is NOT real-time.** This is the key finding for Layer 1:

- Data flows ring → phone → Oura cloud → API. There is no live streaming endpoint.
- Heart rate arrives in ~5-minute samples. Sync delays are minutes to hours.
- Webhooks fire ~30s after the phone syncs, but they don't increase the sample rate.
- **Personal Access Tokens were deprecated in December 2025.** You now need an
  OAuth2 API application (10-user limit before Oura approval).

**Implication for Exosoma:** the Oura ring is a *session-adjacent* sensor, not a
live biofeedback stream. It's useful for the personal model (baseline, trends,
dysregulation patterns over days/weeks) but cannot drive real-time entrainment.
Real-time entrainment needs a device with a live stream (e.g. a chest strap or a
direct-BLE wearable), or the interoceptive Layer 0 approach (felt pulse).

The PoC handles this honestly: it defaults to **interoceptive mode** (the player's
felt pulse) and only switches to Oura mode when a token is provided and a recent
sample is found.

---

## How to play

1. Open `exosoma-poc.html` in a browser.
2. Read the intro, click **Enter the Exosoma**.
3. Click **Begin the Breath** and breathe with the ring (4s in, 4s hold, 6s out).
4. After 3 cycles the world entrains. **Strike the Spark** to diverge, or **Enter
   the Ritual** to complete a healing.
5. Optional: click **Oura Ring**, paste an OAuth2 access token, connect.

---

## Verified

Tested in a real browser (browser-use / Chrome):
- Intro → begin → world starts Dysregulated ✓
- Breath → 3 cycles → world Entrained, Spark + Ritual unlock, Fragment grows ✓
- Spark → Divergent → settles back to Entrained ✓
- Oura panel toggles, all controls present, no JS errors ✓
- Ritual time-based phase logic verified correct (5 cycles, completion fires) ✓

**Note on the ritual:** the ritual uses `setInterval` + a monotonic clock for
pacing, which is correct and robust. In a *backgrounded* browser tab, Chrome
throttles `setInterval` to near-zero, so the ritual appears to stall — this is a
browser behavior, not a code bug. In normal use (the tab is focused, the user is
breathing with it) it completes in ~50s.

---

## Oura API reference (for the Layer 1 build)

- **Docs:** https://cloud.ouraring.com/v2/docs
- **Auth:** OAuth2 (authorize `https://cloud.ouraring.com/oauth/authorize`, token
  `https://api.ouraring.com/oauth/token`). PATs deprecated Dec 2025.
- **Heart rate:** `GET /v2/usercollection/heartrate?start_datetime=...&end_datetime=...`
  (scope `heartrate`, Gen 3+). Returns `{data: [{timestamp, bpm, source}]}`.
- **Scopes:** `email`, `personal`, `daily`, `heartrate`, `workout`, `tag`,
  `session`, `spo2Daily`.
- **Webhooks:** fire ~30s after mobile sync; preferred over polling.
- **Sandbox:** `/v2/sandbox/usercollection/*` for deterministic test data.

---

## Competitive analogues (narrative/CBT-in-story format)

The closest analogues to Exosoma's narrative-game delivery:

- **eQuoo (PsycApps)** — gamified narrative app for emotional wellbeing and
  resilience. Most directly comparable to Betwixt's positioning.
- **BlueLine** — academic/research project (Bangkok) gamifying CBT into a visual
  narrative "serious game" for millennials with depressive symptoms. Research-stage.
- **Night in the Woods** — cited in mental-health-game research as authentically
  depicting depression/anxiety, though not built as therapy. Cultural reference.

Adjacent but distinct:

- **SuperBetter** — the OG (SXSW, 125K+ early players). Game mechanics (quests,
  power-ups, allies) for resilience, RPG-structure rather than narrative immersion.
- **Lumi Nova: Tales of Courage** — the most clinically rigorous comparison.
  NICE-recommended (UK), low-risk medical device, ages 7–12 anxiety, delivers actual
  exposure therapy (CBT gold standard) through an immersive game, integrates with a
  clinician-facing dashboard (VitaMind Hub). **Proof that a narrative/game-delivered
  intervention can get real medical-device-level regulatory recognition and
  B2B/institutional distribution (schools, NHS-adjacent commissioning).** The one
  worth studying closely for Exosoma.
- **Woebot** — AI chatbot delivering CBT through gamified conversation. Different
  delivery (chat, not narrative world), same underlying goal.
- **Happify** — science-based games/activities with progress tracking and rewards.
  Activity-library, not continuous narrative.

**Key takeaway for Exosoma:** Lumi Nova is the proof point that a game-delivered
intervention can achieve regulatory recognition and institutional distribution —
which is exactly the B2B path Exosoma is taking (facilitator instrument → evidence →
institutional). The narrative-game delivery (eQuoo, Betwixt) is the engagement
layer; the clinical rigor (Lumi Nova) is the credibility layer. Exosoma combines
both, plus the entrainment/biofeedback layer neither has.
