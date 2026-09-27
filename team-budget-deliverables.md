# EXOSOMA — Team, Deliverables & Budget (6-Month PoC)

**Status:** Working draft v2
**Date:** 2026-09-09
**Scope:** A workable PoC in 6 months — the closed loop (sense → model → regulate),
a playable game slice, validated sensing, and a small practitioner pilot.

**Founder profile (drives the team shape):** qualified TCTSY facilitator; qualified
enterprise and software architect with 30 years' experience; neuroscience research
background specialising in entrainment. The founder covers the trauma lead, the
architect, and part of the biomed lead (entrainment domain expertise).

---

## 1. PoC success criteria (what "workable" means)

1. **The closed loop works** — sense → model → regulate, with a real facilitator
   and a real wearable, shifts a nervous system *measurably*: within-session
   pre/post HRV-recovery effect size ≥ 0.3, or facilitator-rated state shift in
   ≥ 2/3 of sessions (defined before the pilot starts).
2. **The game engages** — a playable slice: one Resonance Gate, one Spark, one
   Ritual. Enough to prove the "fun" is real.
3. **The sensing is valid** — the wearable's state classification matches facilitator
   observation (the validation study).
4. **A small pilot** — 2–3 real practitioners use it in real sessions and give
   feedback.

Out of scope for the PoC: the full world, the blended-world (AR/VR/HUD) layer,
EEG, haptics, B2C. The PoC is Layer 0–1 (no hardware → one wearable) plus a
playable slice of the game.

---

## 2. Team structure

The founder covers three roles (trauma lead, architect, part of biomed lead), so the
hired team is smaller than the full role list.

| # | Role | FTE | Timing | Core responsibility |
|---|---|---|---|---|
| 1 | Product lead / producer | 1.0 | Full 6 months | Scope, roadmap, integration |
| 2 | Trauma lead (founder) | 0.4–0.5 | Front-loaded, then iteration | Clinical, TCTSY, safety, session design |
| 3 | Biomed lead | 0.3–0.4 | Front-loaded, then validation | Physiology, sensing validity, signal processing |
| 4 | Narrative lead | 0.4–0.5 | Front-loaded, then lighter | World, story, three-act mystery skeleton |
| 5 | Game designer | 1.0 | Full 6 months | Mechanics, playability, the "fun" |
| 5b | Sound designer / composer | 0.3–0.5 | Front-loaded, then iteration | Generative audio, the "world breathing" feedback channel |
| 6 | ML / data scientist | 1.0 | Full 6 months | Personal model, state classification |
| 7 | Architect (founder) | 0.3–0.5 | Front-loaded, then support | Systems, local-first, data pipeline |
| 8 | Engineer | 1.0–2.0 | Full 6 months | Build (app, wearable integration, game) |
| 9 | UI/UX lead | 0.5–1.0 | Full 6 months | Facilitator session view, game UX |
| 10 | Research coordinator | 0.3 | Mid, scaling to 1.0 for the pilot months (4–6) | IRB, consent, study design, data governance |
| 11 | Regulatory + legal (consultants) | 0.1 | Early, then as needed | Wellness-vs-medical, consent, liability |

**Hired FTE:** ~5.8–7.0 (founder's three roles are not hires). The founder's
architecture and entrainment expertise remove the need for a separate architect hire
and lighten the biomed lead. The sound designer/composer is a new addition — sound
is the primary diegetic feedback channel (the "world breathing with you" moment), so
it is load-bearing, not decoration.

---

## 3. Per-role 6-month deliverables

### 1. Product lead / producer (1.0 FTE)

- **PoC scope lock** — a written, agreed scope for the 6 months, with explicit
  in/out list (out: full world, blended-world layer, EEG, haptics, B2C).
- **Roadmap + milestone plan** — month-by-month plan with the four success criteria
  as the milestones.
- **Integration** — the single point that keeps clinical, game, and tech threads
  converging; weekly integration reviews.
- **Risk register** — the top risks (sensing validity, game fun, safety) tracked with
  owners and mitigations.
- **Pilot logistics** — recruiting the 2–3 pilot practitioners, scheduling, feedback
  capture.
- **Budget + vendor management** — hardware procurement, any external services.

### 2. Trauma lead / founder (0.4–0.5 FTE)

- **Therapeutic core spec** — the invariant principles (invitational, choice,
  interoception, pendulation, grounding, no-touch) written as a spec the game and
  tech teams build against.
- **Session design** — the Layer 0 practice (breath, movement, choice) and the
  Layer 1 live-state-informed pacing, as concrete session scripts.
- **Safety architecture** — the fail-safes, contraindications, and the
  "feedback is information, never evaluation" rule, enforced in the product.
- **Trauma-informed review** — sign-off on the game slice and the narrative voice
  (invitational language, no failure states, the "no" is a role).
- **Facilitator training** — a short guide for the pilot practitioners on using the
  instrument.

### 3. Biomed lead (0.3–0.4 FTE)

Lighter than a full biomed lead because the founder brings entrainment neuroscience
expertise. Focus on the physiology and sensing validity the founder doesn't cover.

- **Wearable selection** — pick the off-the-shelf device (Empatica, Polar, etc.)
  with the signal quality needed for the PoC.
- **Signal processing** — artifact rejection and cleaning of HRV/EDA/respiration
  streams.
- **State classification spec** — the physiological definition of the states the
  model must detect (sympathetic/parasympathetic dominance, arousal, dysregulation
  events).
- **Validation study** — the protocol comparing the wearable's state classification
  against facilitator observation and a reference device.
- **Physiology review** — sign-off that the interventions (breath pacing, movement)
  are physiologically sound and safe.

### 4. Narrative lead (0.4–0.5 FTE)

- **World bible v1** — the Exosoma cosmology: the premise, the two forces (Chorus /
  Spark), the vocabulary (Fragment, Fracture, Resonance, Leak), the trauma-safe
  fiction rules.
- **The game slice's story** — the narrative frame for the PoC's one Resonance Gate,
  one Spark, one Ritual.
- **The voice** — the invitational register the world speaks in, written as a style
  guide for the game and UI teams. NOTE (2026-09-16): narrative lead = FOUNDER
  (narrative-voice.md §7: Mythic Body year + lifetime of mythological and
  devotional study + established writing practice). Budget an EDITOR for craft
  tightening, never a ghostwriter — the register cannot be delegated. The
  0.4–0.5 FTE narrative hire converts to founder time + a light editorial line.
- **Three-act mystery skeleton** — the narrative structure (Signal / Resonance /
  Reveal) as a framework, not the full build. (Renamed 2026-09: the ARG concept
  is dropped — it was a reference point only, like Ingress; the live direction is
  blended real+generated visual components, AR/VR/HUD — see exosoma-design.md §7.)
- **The reveal** — the thesis statement ("broken by disconnection, heals through
  connection") drafted, to be validated in the pilot.

### 5. Game designer (1.0 FTE)

- **The playable slice** — one Resonance Gate, one Spark, one Ritual, fully
  designed and playable.
- **Mechanics spec** — the exact rules for convergence tolerance, the Spark
  generation, the Ritual's resonance pattern.
- **The "fun" proof** — a playtest with real people (not just the team) showing the
  slice is genuinely engaging, not just functional.
- **The Pulse** — the ambient world-state feedback (visual + audio) that mirrors the
  group's state.
- **Game feel** — the generative audio and visual language that entrains with the
  group (the "world breathing with you" moment).
- **Difficulty / pacing** — the curve that keeps the slice accessible and
  non-punishing.

### 5b. Sound designer / composer (0.3–0.5 FTE)

Sound is the primary diegetic feedback channel — the "world breathing with you"
moment is the single most powerful feedback in the product. This is load-bearing
craft, not decoration.

- **The generative audio engine** — a continuous, physiological audio stream that
  shifts with the group's state (entrained / divergent / dysregulated), not
  event-triggered sound effects.
- **The "world breathing" moment** — the audible entrainment: when the group
  entrains, the world's heartbeat aligns with theirs and the user *hears* the world
  breathing with them. The core feedback moment.
- **The Chorus / Spark audio language** — warm amber resonance for entrainment,
  sharp cyan ignition for divergence, mapped to the visual language.
- **The voice** — the invitational register the world speaks in, as audio (tone,
  pacing, warmth), consistent with the narrative voice.
- **The exercise library audio** — the direct-layer breathing/somatic exercises,
  matched to state.
- **Sound design review** — sign-off that the audio is calming, non-startling, and
  trauma-safe (no sudden loud cues, no alarm-like tones).

### 6. ML / data scientist (1.0 FTE)

- **State-classification model** — transfer learning from open pretrained
  EEG/physiological time-series backbones, fine-tuned on OUR OWN labeled session
  data (self-report labels as ground truth). Label collection starts WEEK 1
  (founder sessions via the dyad rig + phone testbed), not at pilot time — the
  labeled corpus is the scarce resource and gates everything. (Hiring profile
  shifts accordingly: foundation-model/transfer-learning experience over
  from-scratch signal ML.)
- **Personal baseline** — the per-user model that learns individual patterns, not
  population norms.
- **Dysregulation detection** — real-time detection of dysregulation events.
- **The closed loop** — the model that maps state → suggested intervention, feeding
  the game and the facilitator view.
- **The coerced-entrainment detector (prototype)** — the first version of detecting
  biometrics converging against behavioral resistance. The research contribution.
  The founder's entrainment neuroscience expertise directly informs this.
- **Data pipeline** — the local-first pipeline that keeps autonomic data on device.

### 7. Architect / founder (0.3–0.5 FTE)

Covered by the founder (30 years' enterprise and software architecture). The
deliverables are the founder's own, not a hire.

- **System architecture** — the local-first design: sensing → model → game →
  facilitator view, all on-device.
- **Data pipeline** — the ingestion, cleaning, and storage of autonomic data,
  privacy-preserving.
- **Wearable integration** — the SDK integration for the chosen device.
- **Local entrainment** — the same-room local-network sync for the multi-user slice
  (no cloud).
- **Extensibility** — the layer staging (0→1→2→3) as an architectural seam, so
  higher layers slot in without rework.

### 8. Engineer (1.0–2.0 FTE)

- **The app** — the PoC application (facilitator view + game slice) on the target
  platform.
- **Wearable integration** — the live data stream from the device into the pipeline.
- **The game slice** — the Resonance Gate, Spark, and Ritual implemented.
- **The facilitator session view** — the four views (Pulse, Fragments, World,
  Controls) working in a real session.
- **The closed loop** — sense → model → regulate wired end-to-end.
- **Pilot support** — the build stable enough for 2–3 practitioners to use in real
  sessions.

### 9. UI/UX lead (0.5–1.0 FTE)

- **Facilitator session view** — the glanceable interface: the Pulse, the Fragments,
  the World, the Controls. Must be *less* work than not using it.
- **Game UX** — the player-facing slice: the Resonance Gate, the Spark, the Ritual,
  the Pulse feedback.
- **The invitational voice in UI** — the "offers, never commands" language applied to
  every screen.
- **Accessibility** — the Layer 0 floor usable by anyone, no hardware required.
- **Usability testing** — with the pilot practitioners and real players.

### 10. Research coordinator (0.3 FTE)

- **IRB approval** — for the validation study and the pilot.
- **Consent design** — informed consent for session data, trauma-sensitive.
- **Study protocol** — the validation study (sensing vs. facilitator observation)
  and the pilot protocol.
- **Data governance** — how session data is handled, stored, and protected.
- **Pilot execution** — running the 2–3 practitioner pilot, collecting feedback.

### 11. Regulatory + legal (consultants, 0.1 FTE)

- **Wellness-vs-medical decision** — a written recommendation on the regulatory
  posture, made early.
- **Consent + liability** — the consent forms and liability framework for the pilot.
- **Data handling** — the privacy and data-protection review for the local-first
  architecture.

---

## 4. Phasing over 6 months

- **Months 1–2 (design):** Product lead, trauma lead, biomed lead, narrative lead,
  game designer, sound designer, architect (founder). Define the PoC scope, the
  closed-loop spec, the game slice, the audio language, the validation study
  protocol. Start IRB. The worldbuilding and sound design get their work done here.
- **Months 2–4 (build):** Engineer, ML/data scientist, UI/UX, game designer, sound
  designer. Build the loop, the model, the playable slice, the generative audio.
  Biomed lead validates sensing against reference.
- **Months 4–6 (pilot):** Research coordinator runs the pilot with 2–3 practitioners.
  Trauma lead, narrative lead, and sound designer iterate on feedback. Product lead
  holds the integration.

---

## 5. Budget (AUD, 6 months)

### Lean scenario (1 engineer, part-time leads, off-the-shelf wearables)

| Item | Cost |
|---|---|
| Salaries (5.8–7.0 hired FTE) | $350–450k |
| Hardware + dev tools | $20–40k |
| Legal / regulatory / IRB | $15–30k |
| Contingency (15%) | $60–80k |
| **Total** | **~$445–600k** |

### Fuller scenario (2 engineers, more full-time, EEG dev kits + haptics prototypes)

| Item | Cost |
|---|---|
| Salaries | $500–620k |
| Hardware (more wearables, EEG, haptics) | $40–80k |
| Legal / regulatory / IRB | $30–50k |
| Contingency (15%) | $85–115k |
| **Total** | **~$655–865k** |

The lean scenario is the honest starting point. EEG/haptics is a Layer 3 concern and
does not belong in a 6-month PoC. The founder covering architect + part of biomed
lead reduces the lean budget by roughly $70–90k versus a fully-hired team. The sound
designer/composer adds ~$20–30k to the lean budget — sound is the primary diegetic
feedback channel, so it is not a cut candidate.

---

## 6. If budget is tight, cut in this order

1. **Narrative lead → part-time contract** (front-load the world skeleton, then go
   light).
2. **Engineer → 1.0** (the founder's architecture covers the senior-engineer role;
   one strong engineer can build the PoC).
3. **Regulatory/legal → defer** (make the wellness-vs-medical decision yourself
   early; hire the consultant only when needed).
4. **Don't cut:** the ML/data scientist, the game designer, the product lead, or the
   sound designer. Those four are the difference between a PoC that works and a PoC
   that's a demo — and for Exosoma, sound is the primary feedback channel, so the
   sound designer is load-bearing, not a luxury.

---

## 7. The non-negotiables

- **The product lead is not optional.** With this many disciplines, the integration
  role is what turns six good people into one working product.
- **The ML/data scientist is a moat.** The personal model, the entrainment
  expertise, and the facilitator instrument together are the defensible advantage
  — and the model only exists if labeled session data is collected from day one.
- **The game designer is the "fun."** A game that's secretly therapy and doesn't
  work as a game fails at both.
- **The research coordinator is the B2B thesis.** No validation study, no
  credibility wedge, no B2C conversion.
- **The founder's hours are a plan risk.** Trauma lead 0.4–0.5 + architect
  0.3–0.5 ≈ 1.0 FTE before research-arm work, fundraising, and sales — none of
  which is budgeted anywhere in this document. Track founder hours explicitly
  from week 1; the first thing to delegate is whatever the log shows crowding
  out the clinical lead.
- **The founder's architecture + entrainment expertise is a real asset, not a
  discount.** It removes a hire and informs the coerced-entrainment detector — but
  the founder cannot also be the product lead. Those are separate jobs.

---

*Working draft. Team, deliverables, and budget will evolve with the PoC scope and
validation results.*
