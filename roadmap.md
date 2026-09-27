# EXOSOMA — Roadmap & Staged Implementation

**Status:** Working draft v1
**Date:** 2026-09-09
**Scope:** The full staged path from PoC to institutional distribution, covering the
core product, the B2B instrument, entrainment, neuro-health, and institutional
partnerships. Everything discussed today, sequenced.

---

## 0. The throughline

The world is a nervous system, the player is a piece of it, and healing the world
is regulating yourself. No enemy, no competition, no failure states — the fiction
does the trauma-safe work for you.

**The core loop:** SENSE → MODEL → REGULATE → SENSE.

**The moat:** the personal nervous-system model + the narrative/biofeedback/
entrainment/trauma-specific combination that no competitor has.

**The honest boundary:** prevention/wellness, never treatment. "Supports brain
health," never "prevents dementia."

---

## 1. The staged hardware layers (the spine)

Each layer is complete alone; higher layers enhance, never require; the practice and
the personal model carry across layers; moving up is purely additive.

| Layer | Hardware | Game | Clinical |
|---|---|---|---|
| **0 — The Practice** | None (camera breath phase) | Interoceptive play (felt Pulse) | TCTSY-style practice: breath, movement, choice |
| **1 — The Mirror** | Wearable (HRV/HR/EDA/resp) | Real Pulse, Resonance Gates, Spark | Live state-informed pacing |
| **2 — The Chorus** | + local network | Chorus/Spark multi-player, Rituals | Co-regulation, entrainment |
| **3 — The Deep Body** | + EEG/haptics/AR | Brain-state world, haptic pulse, spatial AR | Richer sensing and delivery |
| **4 — The Lab** | fMRI (research only) | — | Validation, folding findings back |

**Layer 0 is the accessibility floor.** The product must never require a higher
layer.

---

## 2. The two-timescale signal architecture

- **Fast layer (live, in-scene):** EDA, heart rate, respiration, PPG waveform, camera
  breath phase. Drives choice-point availability and live entrainment.
- **Slow layer (session-level, the personal model):** HRV, EEG band powers, fNIRS.
  Shapes the broader arc and the longitudinal model.

**The rule:** never drive the fast layer with HRV. Use fast markers for live
responsiveness, HRV/EEG for the session model.

---

## 3. The narrative content model

**The register (narrative-voice.md):** invocatory, not expository — oral,
rhythmic, repetitive; written for the ear. The three acts are rites of
passage (separation / liminality / incorporation), and every session is a
bounded rite with opening invocation and closing dismissal.

- **Write by state band, not by branch.** A small number of state bands (settled /
  activated / dysregulated), 2–4 texture variants per scene. Same plot, different
  pacing/sentence-length/imagery.
- **Transitions are the hard part.** Short, modular paragraph units that pivot
  gracefully — "like a DJ beat-matching," not a fixed chapter.
- **Real choice points are non-negotiable.** A world that only reflects state
  passively is something happening to the reader, not something they're doing. The
  biometric layer shapes what choices are available or what they mean — it never
  replaces the choice itself. This also honors the trauma-informed "choice and
  agency" principle.
- **The signal reality:** the narrative responds to slow session-level trends, not
  live in-scene reactions. Choice points are the fast, legible layer; biometric state
  shapes the broader arc.
- **Trauma-informed constraints from the first draft:** invitational language only,
  no scene requiring a specific state to progress, an always-available opt-out beat,
  nothing that names or judges the reader's state directly.

---

## 4. The personalization layer

- **State-vs-aesthetic split.** The body drives the state (always diegetic); the
  library styles the skin (palette, harmonic language, prose register).
- **Opt-in, trauma-filtered.** A library is a record of experience, often including
  the painful parts. The user chooses to share, can exclude specific artists/books/
  genres/eras, and the world styles *around* the aesthetic without ever naming the
  source. The personalization is felt, not named.

---

## 5. The roadmap (phased)

### Phase 0 — Validation (now, weeks 0–4)

**Goal:** answer the gating question before building anything substantial.

- **The paper prototype.** One person, one wearable, one week, a human acting as the
  "model." Does the closed loop actually regulate?
- **The signal test.** Does HRV/EDA actually move enough during real reading and
  decision-making to drive any of this credibly? This determines whether the content
  model is live in-scene or session-level arcs.
- **Hardware buy.** Two Polar H10s (live loop), one Empatica E4 (EDA gating device),
  one Muse S Athena (Layer 3 exploration). Oura for the session model.
- **The PoC game** (already built: `poc/exosoma-poc.html`) — Layer 0 interoceptive
  play + Oura integration scaffold. Playtest it.

**Exit criteria:** the loop works; the signal test is answered; the PoC is playable.

### Phase 1 — The consumer product (months 1–6)

**Goal:** a working Layer 0–1 consumer product with the narrative core.

- **Team** (see team-budget-deliverables.md): product lead, trauma lead (founder),
  biomed lead, narrative lead, game designer, sound designer, ML/data scientist,
  architect (founder), engineer, UI/UX, research coordinator, regulatory/legal.
- **The narrative core.** One scene, a few state-band variants, one transition, one
  state-gated decision point. Prove the craft before writing more.
- **The direct layer.** The state-matched exercise library (the no-friction daily
  entry point).
- **The personal-model voice.** The conversational presence that knows the user's
  patterns.
- **The practitioner bridge.** The between-session consented summary (the consumer
  product's practitioner feature).
- **The sound.** The generative audio engine and the "world breathing with you"
  moment — the primary diegetic feedback channel.

**Exit criteria:** the state-driven experience lands with real users; the
personal-model voice drives return usage; the practitioner summary is useful.

### Phase 2 — The B2B instrument (months 6–12)

**Goal:** the live, in-session facilitator instrument — the strategic center of
gravity.

- **The session view.** The Pulse, the Fragments, the World, the Controls. The
  facilitator sees the client's live nervous-system state and uses it to pace,
  pendulate, and choose invitations.
- **The facilitator is in the loop.** The instrument suggests; the facilitator
  decides. A human with clinical judgment is always present.
- **Live entrainment (facilitated only).** The Resonance Gate, the Spark, the
  Ritual — in a controlled session with a qualified professional. Start with
  lower-acuity groups (burnout, chronic stress, high performers); graduate to trauma
  populations once the safety architecture is proven.
- **The coerced-entrainment detector.** The novel research contribution. Detects when
  a client is being swept into group sync against their will and offers the Spark
  role as a legitimate exit.
- **The evidence flywheel.** Consented session data → validation studies → published
  credibility → more practitioners → more data → better model.

**Exit criteria:** 2–3 trusted practitioners use it in real sessions; the validation
study shows the sensing matches facilitator observation; the first efficacy data is
collected.

### Phase 3 — Neuro-health expansion (months 12–24)

**Goal:** the FINGER-aligned brain-health prevention play.

- **Tier 1 — Brain-health wellness.** Position Exosoma as a brain-health tool: HRV
  training, stress reduction, sleep, cognitive engagement. The honest, defensible
  position.
- **Tier 2 — At-risk prevention.** For people at elevated risk (family history,
  ApoE4, high CAIDE score), Exosoma as a scalable delivery vehicle for multidomain
  lifestyle intervention — the FINGER evidence, delivered at consumer scale.
- **The vagal-training throughline.** Exosoma as the non-electrical cousin of VNS —
  training the same vagal pathway without a device.
- **The regulatory posture.** Wellness-vs-medical decision locked. "Supports brain
  health," never "prevents dementia."

**Exit criteria:** the brain-health positioning is credible; the first at-risk
prevention cohort is enrolled; the regulatory posture is defensible.

### Phase 4 — Institutional (months 24+)

**Goal:** institutional distribution and the research/validation path.

- **Institutional/clinical licensing.** Public health commissioning, clinical
  program licensing, payer-adjacent channels — the Lumi Nova path.
- **The FINGER-network partnership.** Partner with the George Institute / the FINGERS
  network to pilot Exosoma as the engagement and entrainment layer for
  brain-health programs in at-risk adults.
- **Layer 3 (EEG/haptics/AR).** The Muse S Athena for brain-state enrichment and
  brain-level entrainment (the Drift). Only if the model needs it.
- **Layer 4 (fMRI).** Research/validation only. Folds findings back into the
  wearable-only inference.

**Exit criteria:** the first institutional partnership; the first at-risk adult
cohort; the brain-level entrainment research program.

---

## 6. Research partnerships (MARCS as the anchor)

The founder has a prior research footprint at the MARCS Institute (Western Sydney
University) — the entrainment work was done there, the founder was slated to help
build the ICNS Deep South supercomputer, and knows the director well. This is the
single strongest institutional asset in the Exosoma picture: not a cold partnership
to pursue, but a **home base to return to**.

### Why MARCS is uniquely aligned

MARCS combines the ageing research and the sensing technology under one roof —
covering the two core expansion angles Exosoma is pursuing:

| MARCS capability | Exosoma angle | Synergy |
|---|---|---|
| **Age Lab** (Serrador: cardiovascular-brain coupling; Siette: dementia risk; Harris: memory) | Neuro-health, at-risk prevention | Scientific validation of the mechanism + the FINGER-aligned prevention population |
| **ICNS** (neuromorphic: event cameras, Deep South) | Sensing, local-first processing | Event-camera breath tracking + neuromorphic on-device model — a differentiated technical stack |

(Child-focused / BabyLab research is deliberately de-emphasised here — too many
regulatory, ethical, and commercial hurdles for a near-term play.)

### What the insider position unlocks

- **The Age Lab validation is a realistic near-term path.** Serrador (cardiovascular-
  brain coupling) and Siette (dementia risk) are the collaborators who could validate
  Exosoma's mechanism and open the at-risk prevention population. With the founder's
  history, this is a "pick up where we left off" conversation, not a cold pitch.
- **The ICNS sensing stack is a real technical differentiator the founder can
  actually build.** The event-camera breath sensor + neuromorphic on-device model
  could make Exosoma's camera-breath tracking and local-first processing work at
  consumer scale. The founder has the insider knowledge to spec it and the
  relationship to get ICNS engaged. This is the deepest technical moat available, and
  the one nobody else can access.
- **The FINGER-network path is geographically close.** MARCS sits in the same
  Greater Sydney cluster as the GenWell-BRAVE/INTEGRITY trials (George Institute +
  UNSW) — a natural link into the FINGERS ecosystem for the at-risk adult brain-health
  work.

### The honest caveats

- **ICNS is a research centre, not a product vendor.** The neuromorphic hardware is
  research, not a consumer component. The event-camera breath sensor is a research
  collaboration that *could* become a product — years out, a research path, not a
  near-term build.
- **The relationship accelerates access, not the science.** The wellness-vs-medical
  decision, the IRB, and the validation studies still have to happen. MARCS
  credibility doesn't shortcut the regulatory/clinical work.

### The realistic path

1. **Near-term:** re-engage the Age Lab (Serrador/Siette) to validate the mechanism
   and open the at-risk prevention population. This is the neuro-health tier, and it
   is now accessible.
2. **Technical moat:** use the ICNS knowledge to spec the event-camera breath sensor
   + neuromorphic on-device model — the differentiated sensing stack.

The relationship is a huge accelerant, but it does not change the fundamental
sequencing: the consumer product and the B2B instrument come first, and MARCS is the
research engine that validates and extends them — not the near-term product itself.

---

## 7. The risk register (the things that could kill it)

| Risk | Mitigation |
|---|---|
| **Entrainment with trauma populations** | Facilitated only, lower-acuity first, coerced-entrainment detector, same-room opt-in. Never autonomous with a vulnerable population. |
| **The overclaim trap (neuro-health)** | "Supports brain health," never "prevents dementia." Wellness-vs-medical decision locked early. |
| **The signal can't drive live responsiveness** | The gating test (Phase 0). If HRV/EDA don't move enough, write for session-level arcs with choice points as the fast layer. |
| **The game isn't fun** | Game designer + sound designer as load-bearing craft. Playtest with real people, not just the team. |
| **The narrative isn't good enough** | Betwixt as the craft reference. Narrative lead who is also trauma-informed, or a somatic-literate editor + strong prose writer. |
| **The personalization re-traumatizes** | Opt-in, trauma-filtered, excludable, felt-not-named. The "no" is data, not failure. |
| **Regulatory cliff (children)** | Pediatric review, parental consent, sharper wellness-vs-medical line — child-focused work deferred until the adult product is proven. |
| **Competitors converge** | The combination (narrative + biofeedback + entrainment + trauma-specificity) is the moat. No one owns it. |

---

## 8. The non-negotiables

- **The product lead is not optional.** Integration turns six good people into one
  working product.
- **The ML/data scientist is the moat.** The personal nervous-system model is the
  defensible advantage.
- **The game designer and sound designer are the "fun."** A game that's secretly
  therapy and doesn't work as a game fails at both. Sound is the primary feedback
  channel.
- **The research coordinator is the B2B thesis.** No validation study, no credibility
  wedge, no institutional path.
- **The founder's architecture + entrainment expertise is a real asset, not a
  discount.** It removes a hire and informs the coerced-entrainment detector — but
  the founder cannot also be the product lead.
- **The honest boundary never moves.** Prevention, not treatment. Wellness, not
  medical device (until the decision is made deliberately). The world never judges.

---

*Working draft. The roadmap will evolve with validation results, pilot feedback, and
regulatory decisions.*
