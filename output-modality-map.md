# Exosoma — Output Modality Map

The full taxonomy of REGULATE outputs: how each maps to a nervous-system
mechanism, what hardware delivers it, how it fits the trauma-sensitive core,
and where it sits in the roadmap.

Companion to `code/core/types.py::REGULATE_MODALITIES` and the "seven
entrainment systems" referenced in `exosoma-design.md` §2/§9. The modalities
are not seven switches — they are seven languages the *World* speaks on
demand, chosen by the deterministic policy from the current state.

---

## The organizing idea

The model classifies a state band (settled / activated / dysregulated /
entrained). The policy chooses a modality. Each output below is a *delivery
mechanism* — the same underlying nervous-system goal (down -regulate, settle,
or co-regulate) reached through a different channel:

| Channel | Modality | What it entrains / targets |
|---|---|---|
| Breath | `BREATH` | parasympathetic reset via respiratory sinus arrhythmia |
| Body | `MOVEMENT` | somatic release, TCTSY conscious-movement lane |
| Sense (auditory) | `AUDITORY` / `AUDITORY_ENTRAINMENT` | brainwave state via sound (binaural/isochronic) |
| Sense (visual) | `VISUAL_BILATERAL` | bilateral cortical activation (EMDR-style BLS) |
| Touch (tactile) | `VIBROTACTILE` / `VIBRO_BREATH` | haptic pacing; vagal/coherence vibe (Apollo-mechanic) |
| Touch (electric) | `ELECTRICAL_TVNS` | vagal nerve stimulation (tVNS) |
| Meaning | `Narrative` (not a modality — the voice) | reframe, hold, invite (Gemma3:4b local) |

---

## Modality-by-modality map

### 1. BREATH (breath pacing)
- **Mechanism:** paced breathing → respiratory sinus arrhythmia → increased
  HF-HRV / vagal tone; the most universal down-regulator.
- **Code:** `SimplePolicy` emits BREATH for DYSREGULATED / ACTIVATED. Built ✓
- **Hardware:** none required (voice-guided). Optionally a pacer visual.
- **Safety:** minimal. Never force cadence that's distressing.
- **Roadmap:** upgrade from static 4-4-6 / 4-6 cue to HRV-coherence *gating*
  (breathe in on the inhale phase of your own HRV) using NeuroKit2 features.

### 2. MOVEMENT (conscious movement / trauma-yoga cues)
- **Mechanism:** somatic release, interoceptive grounding, TCTSY's core.
- **Code:** `MOVEMENT` in enum. Not yet wired to an output.
- **Hardware:** none (guidance only).
- **Safety:** TCTSY is *invitational* — the "no" is a legitimate move. A
  movement cue must never shame or pressure. This is the facilitator-trained
  language; needs the Instrument layer to keep it trauma-safe.
- **Roadmap:** paired directly with the narrative voice describing motion.

### 3. AUDITORY (guided audio / generative diegetic audio)
- **Mechanism:** the "world breathes with you" channel — voice + soundscape
  that reshapes to the user's state. The strongest *engagement* differentiator
  (validated by competitor NeuroHeart.AI).
- **Code:** `AUDITORY` in enum. This is where **NarrativeOutput** already lives
  (the LLM voice); extending it to full generative audio is the natural next
  step.
- **Hardware:** headphones / speakers.
- **Safety:** low. Content must stay invitational.
- **Roadmap:** bind the soundscape's pacing to the live HRV stream.

### 4. AUDITORY_ENTRAINMENT (binaural beats / isochronic tones)  → NEW
- **Mechanism:** two slightly-offset tones per ear → brain perceives a beat at
  the difference frequency. Evidence for consistent EEG frequency-following is
  small/mixed — treat as gentle facilitation, not a driver. Delta (0.5–4 Hz) for
  deep rest / nidra; alpha (8–12 Hz) for relaxed focus; theta for light-sleep
  boundary.
- **Code:** [BUILT] `AUDITORY_ENTRAINMENT` is in the enum (core/types.py) and
  `BinauralPacing` (regulate/binaural.py) implements it — stdlib
  math/struct/wave writing stereo .wav files (no numpy/sounddevice); live
  playback is best-effort afplay only.
- **Hardware:** headphones (stereo).
- **Safety:** LOW RISK. Safe for the large majority, but **not for anyone with
  seizure history / photosensitive epilepsy** when paired with a visual
  component; pure-auditory binaural has no known photic pathway (auditory
  reflex seizures exist but are rare). Gate the *visual* flicker, not the
  binaural.
- **Roadmap:** build `BinauralPacing` adapter emitting a target-frequency wave
  modulated by the state band. High-value, cheap, on-thesis (entrainment is
  Curtis's research lane).

### 5. VISUAL_BILATERAL (EMDR-style bilateral stimulation)  → part-built
- **Mechanism:** alternating left/right stimulus (visual bar, tactile pulsers)
  → bilateral attention → reduces arousal, increases parasympathetic tone,
  supports trauma processing (the EMDR BLS protocol).
- **Code:** `VISUAL_BILATERAL` in enum. Not wired.
- **Hardware:** mobile screen (alternating light bar or moving dot) is free;
  dedicated tactile pulsers exist (NeuroTek etc.) for the tactile variant.
- **Safety:** **VISUAL FLICKER IS THE ONE SEIZURE RISK.** Any *photic*
  variant must be (a) behind a photosensitive-epilepsy screen, and (b) in the
  facilitator-gated / B2B lane only — never a self-directed consumer toggle.
  The tactile-bilateral variant (pulsers) avoids the photic risk entirely and
  is safer.
- **Roadmap:** implement tactile-bilateral first (safe), visual-bilateral as a
  screened facilitator feature. This is a trauma-processing modality — the
  Instrument layer must be present.

### 6. VIBROTACTILE / VIBRO_BREATH (haptic pacing)  → NEW
- **Mechanism:** gentle vibration paced to a rhythm (breath or HRV coherence);
  the Apollo Neuro mechanic (~11% HRV improvement — vendor-claimed, single
  company-affiliated trial). It *stimulates*, doesn't measure.
- **Code:** [IN ENUM] both `VIBROTACTILE` and `VIBRO_BREATH` are in
  `REGULATE_MODALITIES` (core/types.py). Adapter [FUTURE] — no haptic
  output device is wired yet; phone-testbed Haptic.tap is the only
  implementation.
- **Hardware:** Apollo Neuro, or a cheap vibration motor wrapped to the wrist /
  ankle (ESP32 + vibe motor). Sleep/settle lane.
- **Safety:** low; gentle, invitational. Not for sensitive sites.
- **Roadmap:** sleep/settle → `VIBRO_BREATH` at a slow HRV-triggered cadence.

### 7. ELECTRICAL_TVNS (transcutaneous vagal nerve stimulation)
- **Mechanism:** electrical pulses at the vagal-innervated site (neck: Pulsetto,
  ear: Nuropod) → vagal afferent activation → parasympathetic drive. The
  strongest *evidence-based* calm (tVNS Class IIa).
- **Code:** `ELECTRICAL_TVNS` in enum. Not wired (hardware + regulatory).
- **Hardware:** Pulsetto (~$239–469), Nuropod (~$770), medical tVNS devices.
- **Safety:** **HIGH — the sharpest regulatory line in the stack.** Electrical
  stimulation + trauma needs the B2B facilitator-in-the-loop model, never
  autonomous driving. Class IIa medical-device territory.
- **Roadmap:** facilitator-lane only. Wire the command protocol once a device
  is integrated; keep it facilitator-gated.

---

## Risk / staging matrix

| Modality | Risk | Staging | Self-directed? |
|---|---|---|---|
| BREATH | Low | Layer 0 | ✓ |
| MOVEMENT | Low-Mod | Layer 0 | ✓ (invitational) |
| AUDITORY (voice/audio) | Low | Layer 0 | ✓ |
| AUDITORY_ENTRAINMENT (binaural) | Low | Layer 0 | ✓ |
| VISUAL_BILATERAL (tactile) | Low-Mod | Layer 1 | ✓ (screened) |
| VISUAL_BILATERAL (photic) | **High (seizure)** | Layer 2+ | ✗ facilitator-only |
| VIBRO_BREATH | Low | Layer 1 | ✓ |
| ELECTRICAL_TVNS | **High (regulatory)** | Layer 2+ | ✗ facilitator-only |

---

## The seven entrainment "systems" as the game layer

The design doc references "the seven entrainment systems" as the Game layer's
engagement engine. Reading this map, the seven map naturally to the six
REGULATE modalities + narrative:

1. Breath (respiratory)
2. Movement / somatic
3. Auditory (voice + generative soundscape)
4. Auditory entrainment (binaural)
5. Visual/tactile bilateral (EMDR BLS)
6. Vibrotactile / electro-tactile (haptic + tVNS)
7. Narrative (the meaning/reframe layer)

Each is a *way the World regulates through a different sense* — and the policy
selects among them from the live nervous-system state.

---

## Code changes triggered (status 2026-09-15)

- [DONE] `AUDITORY_ENTRAINMENT` and `VIBRO_BREATH` are in `REGULATE_MODALITIES`
  (core/types.py), along with VISUAL_BILATERAL, ELECTRICAL_TVNS, TACS.
- [DONE] `BinauralPacing` exists (stdlib WAV writer, not numpy/sounddevice);
  `NarrativeOutput` guards the AUDITORY voice.
- [OPEN] `SimplePolicy` grows from BREATH-only branches to **state → modality**
  selection (dysregulated → tVNS/bilateral; settle → vibro_breath/binaural
  sleep; trauma-process → bilateral) — gated behind the future SafetyGate.
- [OPEN] A `VibroBreath` haptic adapter; `HAPTIC` and `NONE` in the enum are
  currently unmapped to any adapter.
- [OPEN] The policy chooses only BREATH today (plus optional sustain-alpha) —
  the intro's "chosen by the deterministic policy from the current state"
  overstates the shipped behavior.

---

## The neuromodulation extension (tACS / TMS / NFB / epigenetics)

The map above covers the **endogenous + low-risk exogenous** outputs. The
following extend it into a full *closed-loop neuromodulation* instrument —
the research-lab stack (Brain Products: LiveAmp + NFB/Plasticity + nMod +
BrainCap) mapped onto Exosoma's architecture. The unifying idea: **Exosoma is
already a closed-loop NFB platform** (real-time EEG → feedback → user
self-regulates). These additions fill in the *exogenous stimulus* side and the
*long-term evidence* side.

### 8. TACS / tES (transcranial alternating-current stimulation)  → NEW
- **Mechanism:** alternating current through scalp electrodes at a target EEG
  frequency (e.g. 10 Hz alpha, or theta) entrains cortical oscillations
  directly — the strongest *electrical* version of "brain-wave modification."
  Brain Products nMod is the closed-loop tDCS/tACS stimulator.
- **Code:** [IN ENUM] `TACS = "tacs"` is in `REGULATE_MODALITIES` (core/types.py).
  Adapter [FUTURE — research-lab stack only, facilitator-gated].
- **Hardware:** research tES stimulator (nMod), or an EDA-style gel-electrode
  rig. Needs a stimulator that accepts state-triggered parameters.
- **Safety: HIGH — regulatory.** Electrical stimulation on the scalp is a
  research-only / facilitator-gated intervention. tDCS/tACS is **not** FDA-
  cleared as a treatment (unlike rTMS's psychiatric clearances). This is
  Layer 3, B2B-instrument, never consumer autonomous.
- **Roadmap:** the strongest entrainment *modality*; wire a command stub that
  emits `{"tacs": "alpha_10hz", "site": "DLPFC"}` but gate it behind the
  facilitator/Instrument layer.

### 9. TMS / rTMS / iTBS  → FUTURE / Layer 4
- **Mechanism:** magnetic pulses at a cortical site → targeted neuromodulation
  (iTBS is 3 pulses at 50 Hz in a 5-Hz theta burst, ~3-min sessions, now a
  first-line depression treatment). The strongest-evidence NIBS.
- **BUT — honest hardware wall:** no battery-powered portable **supra-threshold**
  rTMS exists yet (Nature Comms 2025 confirms existing portables are single-pulse
  / low-intensity only). It is also clinical/facilitator-delivered, FDA-cleared
  as a *treatment*, not a consumer instrument.
- **Code:** *documented as future*, not wired — a clear "TMS = Layer 4" note in
  the enum. Do NOT auto-drive.
- **Safety: HIGHEST.** Seizure risk, requires trained clinician, mT protocol.
  Absolutely not autonomous.
- **Roadmap:** reference only. If/once wearable supra-threshold rTMS ships, it
  becomes the flagship Layer-4 facilitator instrument.

### 10. Plasticity / NFB — *this is Exosoma's architecture*, not a new output
- **Reality:** "neurofeedback" (BrainProducts NFB/Plasticity) = realtime EEG →
  feedback (auditory/visual/vibro) → user self-regulates. That is EXACTLY the
  SENSE→MODEL→REGULATE loop Exosoma already implements — where "Regulate" is a
  reflection of the user's own state (endogenous NFB). Exosoma doesn't need
  "add NFB"; it IS an NFB platform, plus narrative + entrainment + exogenous
  stimuli.
- **Implication:** the LiveAmp-class wearable is the high-density EEG upgrade
  path for Exosoma sensing (32-ch + closed-loop SDK), beyond the Muse 2.

### 11. Epigenetics — a validation MARKER, not a realtime output
- **Mechanism:** stress/trauma-responsive DNA methylation (e.g. NR3C1, FKBP5,
  cortisol-response genes) reflects whether the regulation system *worked* over
  weeks/months — a long-term outcome, not a live signal.
- **Code:** NOT an output. Belongs in the **research/validation arm**: measure
  before/after a programme period; correlate with session-store outcomes.
- **Value:** this gives Exosoma a *hard* biological proof-of-efficacy for the
  B2B/clinical pitch — "here's the methylation change after 8 weeks" — beyond
  self-report.

### The full-spectrum instrument

| Modality | Exo/Endo | Site | Stage | Live in code |
|---|---|---|---|---|
| BREATH | Endo | respiratory | L0 | ✓ |
| AUDITORY (voice) | Endo | hearing | L0 | ✓ (NarrativeOutput) |
| AUDITORY_ENTRAINMENT | Exo | hearing | L0 | ✓ (BinauralPacing) |
| VISUAL_BILATERAL | Exo | eye | L1 | enum |
| VIBRO_BREATH | Exo | touch | L1 | enum |
| ELECTRICAL_TVNS | Exo | ear/neck (vagus) | L2 | enum |
| **TACS (nMod/tES)** | **Exo** | **scalp (cortex)** | **L3** | **enum (TACS)** |
| **TMS / iTBS** | **Exo** | **scalp (cortex)** | **L4** | **future note** |
| **Epigenetics** | — | **-omics** | **validation** | **research arm** |

The policy grows into a **closed-loop neuromodulation controller**: classify
brain-state → choose the safest effective modality, escalating from
endogenous (breath/NFB) to low-risk exogenous (binaural) to facilitator-gated
(tES/tVNS) to clinical (TMS). This is the Brain Products "brain-state-dependent
stimulation" (Zrenner) loop, rebuilt as an accessible instrument.



---

## 2026-09-17 addendum: the musical voice of the beat (minimum-effort output design)

Born of a late-night thread: "could syncing brainwaves sound like music?"

**The design: beating pairs.** Two near-unison consonant carriers whose
DIFFERENCE is the brain-band target — the binaural/beat architecture
already built, with musically chosen frequencies instead of arbitrary ones:

| Pair | L | R | Beat | Use |
|---|---|---|---|---|
| schumann | 220.00 | 227.83 | 7.83 Hz | alpha-adjacent default flavor |
| alpha | 220.00 | 230.00 | 10 Hz | relaxed calm |
| theta | 192.00 | 196.00 | 4 Hz | deep relaxation |
| delta | 128.00 | 130.00 | 2 Hz | rest / nidra |

Fused perception: one gently wavering tone. When the wearer's EEG
approaches the target band, endogenous rhythm phase-locks to the
envelope and the wavering smooths — **arrival made audible**, an honest
perceptual reward with zero composition engine. ~15 lines in the
testbed's Binaural object (setTargetAtTime on both oscillators, slow
gain ramp; never a click, never an abrupt stop — session-envelope rule).

**Two mechanisms, both "perceive f" (keep the distinction):**
- *Speaker / mono (AM envelope in the air):* the eardrum physically moves
  at f; envelope following is documented as ASSR (auditory steady-state
  response — brainstem/cortical phase-locking to AM envelopes). The
  firmer scientific footing; real acoustic driving.
- *Headphones / true binaural:* no f component in the air; the beat is
  created by brainstem phase comparison. Weaker evidence for cortical
  entrainment (frequency-following is small/mixed — the map's existing
  caution stands).

**Honesty caveats (corpus discipline):** octave translation of
physiological frequencies is associative flavor, not established
mechanism; Schumann/7.83 Hz "meaning" is folklore-adjacent — flavor
never claim. The 18.98 Hz "ghost" line (Tandy's infrasound hypothesis)
goes in the curiosity drawer, NOT the output enum: unproven, and any
real effect at perceptual levels would read as a dysregulator (it's the
saccade/unease frequency region), so it is out of scope for a
regulation instrument.

**Placement:** the auditory voice of SessionPulse (the shared-rhythm
design, 2026-09-16 output-side discussion) — in dyad mode both channels
ride the same pair, both wearers hear the same wavering. Rides the same
safety profile as existing binaural (no photic pathway; never named to
users as "entrainment" per narrative-voice.md §6).

**Founder's note (2026-09-17, verbatim intent):** "regarding the scary
thing and state dependent cadence and closed loop entrainment, that's
fine for n=1 ie me as a test subject and we should explore it
thoroughly, but note will have to be addressed very carefully in the
full setup for n>=2."

**The n=1 / n≥2 research ethics split (design rule, follows the corpus):**

- **n=1 (founder as subject): full exploration authorized.** State-
  dependent cadence, closed-loop frequency steering, the full
  entrainment control space — the founder is a consenting adult, an
  entrainment researcher, and the instrument's own designer; self-
  experimentation is the whole point of the n=1 lane (wider-path-
  review.md Path 1; research-precis kill-condition discipline). Every
  session is labeled data regardless of outcome. Explore thoroughly.

- **n≥2 (any other person): the closed-loop control problem changes
  category.** Driving cadence from a measured state and observing that
  state respond is, for a second person, an influence act on their
  autonomic system without their full understanding of the mechanism —
  exactly the "scary" flinch, now technically real. Rules that follow
  (enforced in policy, not documentation):
  1. **Explicit, mechanism-level consent** before any closed-loop
     steering for a non-founder participant: not just "audio plays" but
     "the rhythm follows your body's state; here is what that means;
     here is the door." The container's threshold is named in plain
     words (narrative-voice.md §4: entering the circle knowingly).
  2. **Fixed-cadence default for n≥2.** First sessions with any new
     participant use static, pre-agreed cadences (the pacer at a spoken
     rhythm, the beat-pair fixed) — open-loop. Closed-loop steering is
     an explicit escalation, consented per-session, never a silent
     default. The L0 product shape may never need it (breath pacing
     alone is the evidence-backed modality).
  3. **The facilitator holds the cadence authority** in any n≥2 session
     (as with every other modality): the holder can drop the loop to
     open-loop or silence at any moment, and participants know that.
  4. **Dyad/group mode is the measured boundary case:** shared-rhythm
     (both wearers, same pulse) is communitas and is consentable; but
     *asymmetric* steering (driving one wearer's rhythm from the
     other's state, or the system steering convergence) is
     coerced-entrainment territory — the detector's exact remit — and
     is facilitator-gated research only, never a product behavior.
  5. **The coerced-entrainment detector is a shipping prerequisite**
     for ANY closed-loop cadence control at n≥2 — the container's
     enforcement layer must exist before the capability it polices.
  6. **Consent is revocable mid-session without explanation** (the
     sacred door) and the system must visibly drop to open-loop when
     revoked — the participant can HEAR/FEEL the rhythm stop following
     them, which is the honest signal that consent was heard.

This split is the research-arm's line between exploration and exposure,
and it is deliberately asymmetric: the researcher may experiment on
self; the instrument may not experiment on others.
