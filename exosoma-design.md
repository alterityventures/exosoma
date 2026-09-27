# EXOSOMA — High-Level Design Document

**Status:** Working draft v2
**Date:** 2026-09-09
**Author:** Curtis Fox (qualified TCTSY facilitator) + Hermes
**Classification:** Internal concept / design

---

## 1. Vision

Exosoma (exo = outside, soma = body) is a somatic therapy platform that closes the
biofeedback loop: it doesn't just measure your nervous system — it regulates it, in
real time, through the channels your nervous system already uses (breath, movement,
sound, touch, and later direct neural signals). It is a game, a world, and a
therapeutic instrument in one.

**The throughline:** the world is a nervous system, the player is a piece of it, and
healing the world is regulating yourself. No enemy, no competition, no failure
states — the fiction does the trauma-safe work for you.

**The core loop:**

```
SENSE → MODEL → REGULATE → SENSE...
```

- **Sense** — continuous autonomic data: HRV, HR, respiration, EDA, temperature,
  movement. The signal of interest is *state*, not numbers.
- **Model** — a local model that learns *your* baseline and *your* patterns. The
  moat: a personal nervous-system model nobody else can have.
- **Regulate** — intervene through the right channel for the current state: breath,
  movement, sound, touch.
- **Learn** — every intervention's effect feeds back into the model.

---

## 2. The three faces (one product)

| Face | Role | Layer |
|---|---|---|
| **Game** | Engagement engine | The seven entrainment systems |
| **World** | Meaning engine | The narrative, the mystery, the blended-world layer (§7) |
| **Instrument** | Safety + clinical engine | The facilitator, the trauma-sensitive core |

The game makes the work engaging; the world makes it meaningful; the instrument
makes it safe. The facilitator is the hinge that keeps the game safe and the therapy
effective.

---

## 3. The therapeutic core (invariant, survives every layer)

Built on the shared core of all trauma-sensitive somatic work (TCTSY, somatic
experiencing, sensorimotor, polyvagal-informed, Hakomi, etc.). The platform is
modality-agnostic; the facilitator brings whichever modality fits the moment.

- **Invitational, never imperative** — offer, don't command.
- **Choice and agency** — the client always chooses; "no" is data, not failure.
- **Interoception** — feeling the body from inside, not performing for a metric.
- **Pendulation / titration** — moving toward and away from activation in manageable
  doses.
- **Grounding and resourcing** — establishing safety before exploring activation.
- **The body as the site of the work** — not talk, not cognition.
- **Trauma-informed safety** — no touch without consent, no coercion, no
  re-traumatization.

**Feedback is information, never evaluation.** The system never says "your HRV is
bad." It says "I notice your heart is racing — would you like to try a grounding
breath?" The data is a mirror, not a score. This must hold at every layer.

---

## 4. The staged layers (hardware involvement)

Each layer is complete alone; higher layers enhance, never require; the practice and
the personal model carry across layers; moving up is purely additive.

| Layer | Hardware | Game | Clinical |
|---|---|---|---|
| **0 — The Practice** | None | Interoceptive play (felt Pulse) | TCTSY-style practice: breath, movement, choice |
| **1 — The Mirror** | Wearable (HRV/HR/EDA/resp) | Real Pulse, Resonance Gates, Spark | Live state-informed pacing |
| **2 — The Chorus** | + local network | Chorus/Spark multi-player, Rituals | Co-regulation, entrainment |
| **3 — The Deep Body** | + EEG/haptics/AR | Brain-state world, haptic pulse, spatial AR | Richer sensing and delivery |
| **4 — The Lab** | fMRI (research only) | — | Validation, folding findings back |

**Layer 0 is the accessibility floor.** The product must never require a higher
layer. Layer 0 is a complete, valuable product on its own.

### Biometric markers: fast vs. slow (correcting the HRV-only assumption)

Most tools default to HRV because it is what consumer wearables expose and what the
literature supports — not because it is the best real-time signal. HRV is *derived*
(computed from inter-beat intervals), needs a 30-second-to-minutes window to be
stable, and is a slow, weak signal during passive activity (reading, deciding). It is
a poor marker for live responsiveness.

The right architecture maps markers to the two timescales:

| Marker | Latency | What it reflects | Availability |
|---|---|---|---|
| **EDA (skin conductance)** | Phasic response 1–3s | Sympathetic arousal (clean, no parasympathetic confound) | Rare in consumer (Empatica) |
| **Heart rate** | Instantaneous | Arousal (confounded by movement) | Ubiquitous |
| **Respiration rate** | Fast | State (under voluntary control) | Some wearables |
| **PPG waveform features** | Fast | Vascular tone (sympathetic), faster than HRV | Ubiquitous (raw PPG) |
| **Pulse transit time** | Fast | Sympathetic, blood-pressure related | Research devices |
| **Pupil** | Sub-second | Arousal / cognitive load (needs luminance control) | Research wearables; open-source (MEYELens) |
| **HRV (RMSSD / HF)** | 30s–minutes | Vagal tone, resilience | Ubiquitous |

- **Fast layer (live, in-scene):** EDA, heart rate, respiration, PPG waveform, pupil.
  These can actually respond in real time — they drive choice-point availability and
  live entrainment.
- **Slow layer (session-level, the personal model):** HRV. Fine here, because there
  is time to accumulate a stable window. This shapes the broader arc and the
  longitudinal model.

**The mistake to avoid:** trying to drive the fast layer with HRV. The honest design
uses fast markers for live responsiveness and HRV for the session model.

### The metabolic/context layer (added 2026-09-27 — the confound-control insight)

Above the fast/slow split sits a third class of input that is neither live signal
nor session arc: **the body's chemical state, measured continuously** (glucose via
CGM; ketones on the same Abbott family; lactate and eventually cortisol/catecholamines
as wearables mature). These channels are too slow (ISF lags blood 5–15 min) to drive
anything live, and they are not arousal channels — their job in the loop is
**disambiguation**. Reactive hypoglycemia subjectively mimics anxiety (shakiness,
palpitations, dread); sleep debt is the largest next-day HRV suppressor; meals drive
glucose/mood/palpitation confounds. A continuous glucose stream lets the model say
"this arousal is blood-sugar, not psychological" — a distinction no polygraph-class
instrument has ever had. Two consequences for the design:

- **The facilitator wears the stack too.** Facilitator metabolic/sleep state is a
  measured covariate of every session (the instrument's own instrument), which is the
  facilitator-instrument-first thesis applied to chemistry.
- **Session-data hygiene:** an unexplained CGM excursion that doesn't correlate with
  the meal log is a candidate substance/supplement interferent signal (the
  documented CGM cross-reactor catalog: acetaminophen, vitamin C, uric acid, l-DOPA,
  high-dose salicylate...). The model must not read interferent artifacts as metabolic
  context — flag, don't interpret. (Route×analyte survey + cross-reactor catalog:
  biometric-sensing-hardware skill, route-analyte-matrix.md; Libre 3 Plus chosen as
  the loop's CGM — pharmacy-accessible in AU, 1-min granularity, Juggluco LAN ingest
  path, filtered stream.)

The channel-combination logic (which sensors disambiguate which states) is codified
in the skill (state-inference-channels.md): single channels are hopeless, pairs and
triples identify — HR↑+EDA↑+pupil↑+breath↑ = emotional arousal; HR↑+movement+lactate↑
= exertion; HRV↓+glucose on a falling curve = blood-sugar anxiety, not psychological.
The honest ceiling stands: the stack reads autonomic + metabolic + gross cortical
state — arousal, exertion, metabolic state, sleep fragmentation, vagal tone — and
never specific emotions, thoughts, or deception. The instrument extends the
facilitator's perception; it does not replace it.

### Test hardware (personal testing)

The Oura ring is fine for the *session-level* model (HRV trends, baseline, sleep)
AND, since the open_oura live-hr path (2026-09), can drive a live HR/IBI stream —
verified in code (sense/oura.py, `OuraSense`). Caveats: it still exposes no EDA,
and live HR/IBI only arrive while the ring sits on its charging dock, so the H10
remains the primary live-layer strap for worn sessions.

For testing the real-time entrainment concept, the devices that expose fast
markers over BLE:

- **Polar H10 chest strap (~$90–120 USD)** — the cheap, essential first buy.
  Real-time HR and HRV over BLE, ECG-grade accuracy, developer SDK. Buy two to test
  the live entrainment loop (two people, heartbeats converging in real time).
- **Empatica E4 (~$1,700 USD) / EmbracePlus (~$1,000+)** — the device that unlocks
  the true fast layer. The only consumer-accessible device with **EDA** (fires in
  1–3s, purely sympathetic). Also PPG, temperature, accelerometer, developer API.
  This is the gating device: it answers whether live in-scene responsiveness is
  credible, or whether the content model is session-level arcs.
- **Muse S Athena (~$475 USD)** — the Layer 3 brain-state device. EEG + fNIRS + PPG
  + IMU in one soft-fabric headband. See the Layer 3 subsection below for the full
  application. Optional, for exploring whether brain-state signals add to the model.

**Recommended buy order (corrected 2026, verified):** the **Polar H10** first (A$150, real-time ECG-grade HR/HRV over BLE, answers the core-loop question, and it's the HR leg the RSA/breath-coherence testbed needs), then **Empatica / EmbracePlus** when EDA is needed (the one consumer device with BLE-exposed raw EDA), then a **Muse-class headband** (EEG, exploratory/Layer 3). Buy two H10s to test the live entrainment loop (two people, heartbeats converging). Verify current prices at purchase — figures below were checked live in 2026.

### EDA on a phone (no phone has a built-in galvanometric sensor)

No phone has a built-in EDA/GSR sensor — it is a contact signal requiring electrodes
on the skin, and no manufacturer has put them in. Practical options:

- **eSense Skin Response (~€149–159 incl. VAT; ~A$260–300 landed)** — a small finger-electrode
  sensor that plugs into the phone's 3.5mm audio jack (or USB-C/Lightning adapter) and measures
  skin conductance through the microphone input. No Bluetooth, no battery, no calibration.
  (Note: earlier drafts quoted ~€50–80; that figure was generated without a live price check
  and is wrong — verify current pricing before purchase.) This is the cheap way to test the
  EDA fast layer right now — it answers the gating question (does EDA move enough during
  reading/deciding to drive live responsiveness?) for ~€150 instead of ~$1,700 for an Empatica.
- **Samsung Galaxy Watch8 (2026)** — the first mainstream consumer wearable with a
  developer-accessible EDA sensor, exposed via the Samsung Health Sensor SDK
  (`EDA_CONTINUOUS` tracker, 1Hz). This is the mainstream signal: the fast-layer
  hardware is becoming commodity, a tailwind for the whole concept.

**Implication for Exosoma:** camera gives breath phase (free, fast); a cheap eSense
plug-in gives EDA (the cleanest sympathetic marker). Together, a phone + eSense can
do a surprising amount of the fast layer without a premium wearable — good for
testing and focused sessions. The Galaxy Watch8 is the more product-ready path but is
a watch (not a ring) and is new. The eSense is a finger-clip biofeedback device, not
a seamless "wear all day" experience.

### Layer 3 — the Muse S Athena (brain-state enrichment)

*Note: the device actually in-house is a Muse 2 (4ch EEG + PPG, no fNIRS —
see sense/muse.py, the MuseSense adapter). The Athena remains the Layer-3
reference device; the Muse 2 covers the EEG/PPG subset for now.*

The Muse S Athena (~$475, 41g, 10hr battery, BLE 5.3) is the first consumer headband
to combine four sensor modalities in one wearable:

- **EEG** — 4 channels (TP9, AF7, AF8, TP10) at 256Hz, 14-bit, dry electrodes with
  active noise cancellation; +4 auxiliary channels (FPz + 3 AUX) for EOG/EMG/extra
  EEG in 8-channel mode.
- **fNIRS** — 5-optode bilateral frontal-cortex hemodynamics (blood flow + O2) at
  64Hz. The standout: it measures *metabolic* brain activity, not just electrical.
- **PPG** — triple-wavelength (IR 850nm, near-IR 730nm, red 660nm) at 64Hz, 20-bit.
  Gives heart rate and HRV.
- **IMU** — 3-axis accelerometer + gyroscope at 52Hz.

Validated: expert-level sleep staging (Kappa 0.76), signal quality comparable to
clinical-grade ambulatory EEG.

**The critical SDK fact:** raw data is NOT available from the consumer app — Muse
requires a HIPAA-compliant, IRB-approved research license for raw streams (LSL/OSC
to Python/lab tools). But the Athena BLE protocol has been reverse-engineered
(Amused-EEG/amused-py, MIT, pure Python): it streams EEG (4ch/8ch at 256Hz),
PPG/fNIRS optics (8ch at 64Hz), HR/HRV from PPG, and IMU directly over BLE, no
proprietary SDK. This is the practical PoC route.

**Application to Exosoma (Layer 3, not a PoC requirement):**

- **Slow layer (session-level model) — the primary use.** EEG band powers (delta,
  theta, alpha, beta, gamma) → arousal, attention, meditation depth. fNIRS prefrontal
  hemodynamics → cognitive load and emotional regulation (the prefrontal cortex is
  central to regulation, so fNIRS gives a direct window HRV/EDA only approximate).
  PPG HR/HRV cross-validates the wearable data. Feeds the personal model: how the
  user's brain responds to different practices.
- **Fast layer (live responsiveness) — limited, same as HRV.** EEG needs seconds to
  tens of seconds for a stable spectral estimate. The one genuinely fast EEG signal
  is the event-related potential (ERP, ~100–300ms) — theoretically could drive a
  choice-point response before the user consciously decides, but speculative and hard.
- **Brain-level entrainment — the interesting one.** The design's entrainment is
  autonomic (HRV/EDA convergence). The Athena adds a brain-level dimension: two
  people's EEG alpha rhythms or fNIRS hemodynamics synchronizing. A deeper version of
  the Drift — not just heartbeats converging, but brainwaves. Genuinely cutting-edge,
  a real differentiator, and the furthest-out layer.
- **Sleep and recovery (longitudinal model).** Expert-level overnight sleep staging
  gives the personal model a rich longitudinal signal: how sleep relates to next-day
  regulation, recovery patterns, baseline shifts. The "Return" loop gets much deeper.

**Honest limits:** it's a Layer 3 device, not a PoC requirement; raw data needs the
research license or the open-source BLE path; EEG is a slow signal for live
responsiveness; it's a headband (focused sessions, not all-day wear).

**Strategic read:** the Athena is the most interesting Layer 3 device because it adds
a brain-level dimension no other consumer device has (fNIRS + EEG + PPG in one
headband). It could eventually power brain-level entrainment — the deepest version of
the Drift. But it's a "later, if the model needs it" capability, not the core loop.
Buy it for exploration; use the open-source BLE path for raw data; treat it as Layer
3 brain-state enrichment.

### REGULATE outputs (the output side of the loop)

The sensing/hardware content above is the SENSE side. The REGULATE side — devices
that actively regulate the nervous system rather than just read it — completes the
loop from both directions. No device maker closes the loop: each does one modality
with thin software, none senses → decides → regulates with the right modality. That
closed-loop intelligence is Exosoma's model.

The landscape (see regulate-technology-landscape.md for detail):
- **Electrical tVNS** — Pulsetto (neck, ~$239–469, thin software), Nuropod (ear, ~$770,
  most-validated consumer), tVNS (EU Class IIa medical device — a regulatory
  class, not an evidence grade; RCT evidence for acute HRV/autonomic effects is
  moderate, anxiety evidence mixed).
- **Vibrotactile** — Apollo Neuro (~$349+$99/yr, does NOT measure — it stimulates;
  ~11% HRV in the Pittsburgh RCT).
- **Visual/tactile bilateral** — EMDR devices (NeuroTek light bars + pulsers,
  ~$35–800); BLS at ~1 Hz reduces arousal and increases parasympathetic tone during
  trauma recall.
- **Magnetic (TMS)** — not yet a viable consumer category; treat as furthest-out.

**The strategic move: Exosoma is the brain that chooses the output, not a device
maker.** Integrate the devices as REGULATE actuators behind the personal nervous-
system model — always invitational (offer, never auto-drive), with the safety
gating of §10 and output-modality-map.md in force:
- Low arousal / dysregulated → **offer** breath pacing first; electrical tVNS
  only as a facilitator-gated option in facilitated sessions (§10 — never
  auto-driven; the code comment agrees: "tVNS is NOT auto-driven here").
- Sleep/settle → **offer** gentle vibro-breath / binaural. Apollo is CLOSED
  (no public SDK; see libraries-and-security.md §3) — not an integration
  candidate.
- Trauma processing / EMDR-style → **offer** bilateral visual/tactile
  stimulation woven into the narrative world.

**The outside-the-box version:** the narrative game becomes the interface; the device
is the hidden actuator. The user thinks they're moving through a story; their
nervous system is actively regulated by the right modality for their state. The
diegetic thesis applied to the output side — the world isn't just reflecting state,
it's *regulating* it. **Consent line (non-negotiable):** a hidden actuator is
covert influence on autonomic state — permitted only facilitator-mediated, or
fully disclosed and consented in the consumer product. The invitational core
("no is always a move") outranks this idea.

**Honest caveats:** electrical tVNS + trauma needs the B2B facilitator-in-the-loop
model, not autonomous driving; the regulatory line sharpens (tVNS is Class IIa);
TMS isn't consumer-ready; device integration is fragile (different protocols/APIs).

---

## 5. The world (narrative framework)

### The premise

There is a place called the **Exosoma** — a vast, living structure that is the
"external body" of a civilization. It senses, remembers, and regulates itself the
way a nervous system does. But it has been **fractured** — its parts have stopped
communicating, its rhythms have desynchronized, and it is slowly dysregulating. The
player's job is not to fight anything. It is to reconnect the Exosoma's parts — to
help a broken nervous system find its rhythm again.

The player is a **Soma** — a being who carries a fragment of the Exosoma's lost
rhythm inside them. Every player is literally a piece of the world's nervous system.
When you regulate, the world regulates. The fiction and the mechanic are the same
thing.

There is no enemy. The enemy is dysregulation itself — and you can't defeat
dysregulation by fighting it. You can only regulate it.

### The two forces

- **The Chorus** — the entrainment force. The Exosoma's connective tissue: the
  rhythms that bind its parts together. Aesthetic: resonance, convergence, warmth,
  the color of a steady heartbeat. The social-engagement state — connection, safety,
  belonging.
- **The Spark** — the divergence force. The Exosoma's activation: the sharp signal
  that says "here, now, act." Aesthetic: ignition, clarity, the color of a spike of
  attention. The mobilization state — agency, alertness, the capacity to act.

The Exosoma is healed by **both forces in dynamic balance**, never by one winning.
A Chorus that never diverges is a world that can't respond to danger; a Spark that
never rests is a world that burns out. The player's journey is learning to move
between them — which is, precisely, nervous-system regulation.

### The narrative layers

- **Layer 1 — The personal thread (solo).** Each player has a **Fragment** — a piece
  of the Exosoma's lost rhythm that only they carry. As the player regulates, the
  Fragment "wakes," revealing memories of the Exosoma's past and pieces of the
  mystery. The personal model is the Fragment's memory.
- **Layer 2 — The shared thread (cooperative).** The Exosoma's parts reconnect when
  Fragments resonate together. This is the entrainment layer. The fiction gives the
  co-regulation a reason: you're not just breathing together, you're reconnecting
  the world's nervous system.
- **Layer 3 — The mystery (the blended-world layer).** Beneath both threads: what fractured the
  Exosoma? Discovered through play, never stated. The reveal is the thesis: the
  Exosoma was never broken by an enemy. It was broken by disconnection. And it heals
  the same way it broke — through connection.

### The world-building vocabulary

- **The Exosoma** — a living structure that is a civilization's external nervous
  system, fractured and dysregulated.
- **The Soma** — the player, carrying a Fragment of the Exosoma's lost rhythm.
- **The Chorus** — the entrainment force: connection, resonance, the
  social-engagement state.
- **The Spark** — the divergence force: activation, agency, the mobilization state.
- **The Fragment** — the player's personal thread: solo practice, personal model,
  piece of the mystery.
- **The Fracture** — the central mystery: what broke the Exosoma.
- **The Resonance** — the cooperative mechanic: Fragments entraining, the world
  reconnecting.
- **The Leak** — the blended-world layer: the Exosoma present in the room with you.

### The trauma-safe fiction

- **No failure states.** You can't lose, because there's no enemy and no competition.
- **The "no" is a legitimate move.** A player who can't entrain isn't failing the
  Chorus — they're being a Spark.
- **Invitational language is the world's voice.** The Exosoma never commands. It
  offers.
- **The world is a mirror, not a judge.** It reflects your state back without
  evaluating it. The world is itself a trauma survivor — it was fractured — so it
  never blames you for what it feels.

---

## 5b. The personalization layer (styling the world around the user)

The world can be styled around the user's own library and playlists — audio, video,
text — so it feels like *theirs*, not a generic fantasy. This deepens the personal
model from physiology to identity: the model learns not just how the body regulates,
but the cultural texture of the user's inner world. It is a genuine differentiator
and a strong retention engine — a world that looks and sounds like your books and
music is a world you want to return to.

### The state-vs-aesthetic split (the design rule)

A library reflects *taste*; the body reflects *state*. These are different signals,
and conflating them breaks the diegetic thesis. The rule:

- **The state layer is always diegetic, always physiological.** The world's *state*
  (entrained / divergent / dysregulated) is driven by the body, never by taste. This
  is non-negotiable — it is the whole point of "an environment that listens."
- **The aesthetic layer is the "skin" of the world.** The palette, the harmonic
  language, the imagery, the prose register — styled around the user's library and
  playlists. This is taste, and it is where personalization lives.

The body drives the state; the library styles the skin. That keeps "an environment
that listens" intact while adding "an environment that feels like yours."

### The playlist-to-audio connection

The user's playlists can directly inform the generative audio engine's palette — the
"world breathing with you" moment can breathe in a harmonic language that is *the
user's own*. This is the strongest version of the idea: the primary diegetic feedback
channel, styled by the user's actual musical identity.

### The trauma-informed constraint (why this needs care)

A library is not a neutral preference signal — it is often a *record of experience*,
including the painful parts. A song that was playing during a traumatic event, a book
read in a dark period. If the world styles itself around that, it can be
re-traumatizing — the exact failure mode the safety architecture exists to prevent.
So the personalization is never naive:

- **Opt-in, not automatic.** The user chooses to share their library, and can revoke
  it at any time. Never scraped silently.
- **A trauma-informed filter.** The system is conservative about what it draws on,
  and the user can exclude specific artists, books, genres, or eras. "This playlist
  is off-limits" is a first-class control.
- **The "no" is data, not failure.** If the user declines to share, or excludes
  content, that is respected and never pushed. Consistent with the invitational core.
- **The world never references the source directly.** It styles *around* the
  aesthetic — the harmonic language, the palette, the register — without surfacing
  "here's a song from your playlist." The personalization is felt, not named. This
  keeps it from becoming a mirror of painful memories and preserves the diegetic
  illusion.

### The honest read

The personalization layer is a strong differentiator and retention engine, but it is
a *personalization* feature, not a *state* feature. It must be treated as such:
opt-in, trauma-filtered, and layered on top of the diegetic core, never replacing it.
Done that way, it makes the world feel like it belongs to the user. Done naively, it
is a re-traumatization risk.

---

## 6. The game (entrainment mechanics)

**Core principle: biometrics ARE the input.** The players' nervous systems are the
game's actual control surface. The biofeedback is diegetic — it's the world itself,
not a number on a screen. This is what makes it a game and not a dashboard.

### The seven systems

1. **The Pulse (ambient world-state).** The world's living rhythm is driven by the
   group's collective HRV. Entrained → world calm, lush, revealing. Dysregulated →
   world fractured, dissonant, obscured. The world is a mirror of the group's
   nervous system, and it never judges.

2. **Resonance Gates (entrainment mechanic).** Doors that unlock only when players'
   heartbeats converge within a tolerance for a sustained moment. The gate never
   demands a specific target — it asks the group to find each other's rhythm, which
   is the actual therapeutic act.

3. **The Spark Key (divergence mechanic).** A divergent player — one who deliberately
   breaks sync — generates a "spark" that opens a path the entrained group can't
   reach. "The Chorus holds the door, but only a Spark can light the way." The
   mobilization state as a legitimate, valued role. The game's answer to the "no"
   problem.

4. **The Fracture (honest mirror).** The world's dysregulation made visible. Not
   punishment — honest reflection. The world shows you what it looks like from where
   you are.

5. **The Ritual (set-piece).** Large-scale entrainment events — the cooperative
   "boss" encounters, but they're rituals, not bosses. The group must hold a
   resonance pattern together to complete a healing. The transcendent moment:
   co-regulation at scale.

6. **The Fragment (personal thread).** Each player's Fragment is their personal model
   made narrative. It remembers how they regulate and "grows" as they practice. The
   solo layer's reward and the personalization engine.

7. **The Leak (blended-world layer).** The world present in the room: AR/HUD/VR
   components that blend the real and generated worlds, state-reflective, always
   invitational. The mystery layer and the ambient presence engine.

### The balance meta-goal

The world is healthy when both forces are present in dynamic equilibrium. A region
"heals" when it has experienced both entrainment and divergence. The meta-goal is
nervous-system literacy: learning to move between the two states, and knowing when
each is useful.

### Game feel

The Exosoma is a living structure — organic, bioluminescent, breathing. Its
"architecture" is biological: chambers like heart-chambers, corridors like veins,
light that pulses with the group's heartbeat. Chorus is warm (amber, rose); Spark is
sharp (cyan, white-hot). The music is generative and entrains with the group. The
world has a heartbeat, and when the group entrains, the world's heartbeat aligns
with theirs — you literally hear the world breathing with you. That audible
entrainment is the most powerful feedback channel in the game.

### Playable at every hardware layer

The game must be complete at every layer. At Layer 0, the "biometrics" are the
player's own interoception — the game asks you to feel your heartbeat, your breath,
the group's rhythm. The Pulse is felt, not measured. This is a full game, not a demo.

---

## 7. The blended-world layer (was "the ARG")

*Direction re-set 2026-09: the ARG was only ever a reference point (the Ingress
lineage was also considered and dropped). It is NOT a spec. The live question is
the VISUAL layer: components that blend elements of the real world and the
generated world — AR overlays, VR chambers, HUD-style state visualization, mixed
reality — so the world is present in the room with you. The three-act mystery
structure below is retained as narrative-world material that any of those
surfaces could carry; "cryptic messages in the real world" is no longer a
committed mechanic.*

### The central mystery: The Fracture

What broke the Exosoma? Never stated — discovered through play, through fragments,
through the world's own memories. The reveal is the product's thesis: the
Exosoma was never broken by an enemy. It was broken by disconnection. And it
heals the same way it broke — through connection.

### The three acts (narrative structure, surface-agnostic)

- **Act 1 — The Signal (the hook).** The world makes itself noticed. Something
  responds to the player's state that shouldn't. The player discovers the
  Exosoma is not just a game — it's *here*, in the room, on the screen or the
  lens.

- **Act 2 — The Resonance (the merge).** The world's set-pieces are entrainment
  rituals. "The anomaly is in the east chamber at 7pm" is actually a group
  regulation session, framed as gameplay. The mystery is the reason to show up;
  the co-regulation is what happens when they do.

- **Act 3 — The Reveal (the catharsis).** The mystery resolves. The group that has
  been entraining together experiences the resolution together. The world heals,
  and the players heal with it.

### Open design questions (the actual work items)

- Which surface for which layer? HUD/phone-screen for Layer 0–1 (no headset);
  AR overlay for Layer 2–3 (the world in the room); full VR only for dedicated
  chambers (isolation contradicts co-regulation unless multi-user).
- State visualization vs. state judgment: everything the blended layer shows must
  pass the mirror-not-judge test — the world reflects, never evaluates.
- The visual flicker constraint applies to ANY of these surfaces: no rhythmic
  photic stimulation outside the gated bilateral feature (photosensitive-epilepsy
  screening; see output-modality-map.md).

### Safety design

Blended-world events are opt-in, never mandatory. The mystery never pressures —
it invites. A player who doesn't join the shared ritual isn't failing; the game
continues without them.

---

## 8. The facilitator instrument

### The facilitator as Game Master

The facilitator isn't a clinician at a console — they're a Game Master in a world.
They see the group's live nervous-system state and use it to pace, pendulate, and
choose invitations — but the invitations are framed as game events, not clinical
directives. The game proposes; the facilitator disposes.

### The facilitator is also the instrument (added 2026-09-27)

The deepest version of the instrument does not stop at reading the client. Delivery
modulates the deliverer — the facilitator's own nervous system is a state variable of
every session, and the L1 dyad rig already measures it (per-source model windows,
lead/lag cross-correlation of the two RR streams). The facilitator's regulation while
holding the room is a skill the instrument can see; and in the same move the
facilitator's *own* baseline — sleep debt, metabolic state, the difference between
"held and grounded" and "caffeinated and compensating" — becomes a measured covariate
rather than an unexamined assumption. The facilitator instrument therefore has two
directions: it extends the facilitator's perception of the room, and it makes the
facilitator's own state legible — to themselves, first. The voice is part of this
too: the narrator corpus (the founder's recorded delivery — yoga nidra, invitational
script) is the canonical register the narrative layer renders from, and a
delivery-vs-reception contrast (recorded voice heard while instrumented) is a natural
probe pairing for the same rig.

### The session interface (four views)

1. **The Pulse** — the group's collective state: who's entrained, who's divergent,
   who's dysregulated. The extended sense — the thing a facilitator doesn't
   naturally have.
2. **The Fragments** — each player's personal model: patterns, what's worked,
   dysregulation signatures. The facilitator's memory aid and session-planning tool.
3. **The World** — where the group is in the narrative, what's unlocked, what's
   next. The engagement layer.
4. **The Controls** — the game events the facilitator can offer, matched to the
   group's state: a Resonance Gate when the group is ready to entrain, a Spark
   opportunity when someone needs agency, a Ritual when the group is ready for a
   set-piece.

### The facilitator's judgment is the clinical engine

The game's mechanics suggest interventions; the facilitator decides whether and when
to offer them, based on trained judgment and the group's actual state. The game is a
tool, not an authority. The facilitator can always override, decline, modify, or
stop. A human with clinical judgment is always in the loop. *(Build state
2026-09-15: the override is DESIGNED, not built — the dash has admin/user roles
only, no facilitator role or override API. SafetyGate + facilitator role is P1
work; see review-2026-09-15.md.)*

### The two modes

- **Facilitated mode (B2B).** A qualified practitioner runs the session. The game
  is the delivery vehicle; the facilitator is the clinical engine. The professional
  instrument — the wedge product.
- **Self-guided mode (B2C).** The game runs autonomously, but only for lower-acuity
  use, with the practitioner network as referral/oversight. The game's mechanics are
  designed to be conservative, invitational, and never to push. Only defensible
  because the facilitated mode built the evidence and safety architecture first.

### A session walkthrough

1. **Arrival.** Players enter the world. The facilitator sees their live states. The
   game offers a grounding ritual — a Resonance Gate — to establish the group's
   baseline. The group's heartbeats converge; the world calms and reveals.
2. **The Pulse.** The group is entrained. The world responds — light warms, the music
   resolves, the group hears the world breathing with them.
3. **The Spark.** One player is dysregulated — can't entrain. The coerced-entrainment
   detector flags it. The game offers the Spark role. The facilitator confirms. The
   player's divergence becomes a valued capability, not a failure.
4. **The Ritual.** The group completes a large-scale entrainment event. The
   facilitator paces it, watching the group's collective state.
5. **The Leak.** A blended-world set-piece — the group is invited to a shared
   event (AR overlay, projected chamber, or synchronized screens). The
   facilitator decides whether to offer it.
6. **The Fragment.** Each player's personal model grows. The facilitator reviews the
   Fragments between sessions to plan the next session's narrative.

---

## 9. The four-layer architecture

- **The sensing layer** — the extended sense (wearable → EEG → haptics).
- **The game layer** — the engagement engine (the seven systems).
- **The narrative layer** — the meaning engine (the world, the mystery, the blended-world layer).
- **The clinical layer** — the safety engine (the facilitator, the trauma-sensitive
  core).

The facilitator is the hinge that keeps the game safe and the therapy effective.

---

## 10. The safety architecture

- **The coerced-entrainment detector.** The novel research contribution. Detects when
  a player's biometrics are converging but their behavioral signals resist — they're
  being swept into group sync against their will. When detected, the game gently
  offers the Spark role: a legitimate exit framed as a valued role, not a failure.
  Coerced entrainment is re-traumatizing; willing entrainment is healing. That
  distinction is the product's deepest safety feature and its best research
  contribution.
- **Invitational language.** The world never commands. "The Chorus is waiting, if you
  wish to join."
- **No failure states.** Dysregulation is a state the world understands, not a loss.
- **The ritual container.** Regulation mechanics exist only inside a bounded
rite: opening invocation, closing dismissal, bounded time, a holder, a
sacred opt-out, minimal data across the threshold. The clinical safety
architecture and the ritual container are one functional layer — see
narrative-voice.md §4. (This is the answer to the "scary" feedback:
entrainment without a container is raw influence; inside a well-made
container it is the oldest co-regulation practice we have.)
**The facilitator override.** The facilitator can always override the game.
- **The staging floor.** Layer 0 (no hardware) is complete and valuable alone. No
  layer is ever required.
- **Local-first privacy.** Autonomic data stays on device. Same-room local
  entrainment (no cloud) for the multi-user layer. Distributed cloud entrainment
  later, and only with explicit opt-in.

### Entrainment risk & staging (why group entrainment is safe here)

Group entrainment with heavily traumatized people is genuinely dangerous if done
wrong. Coerced entrainment is re-traumatizing — a group can pull an individual into
a state they didn't choose, and for a trauma survivor that is a re-wounding, not a
bad experience. The press risk is real and asymmetric: one incident ("this app made
my trauma worse") is fatal for a wellness product. This is the correct caution, and
it is the reason the safety architecture above exists — not a feature bolted on to
manage risk, but the entire design thesis.

The danger is concentrated in the *autonomous consumer* version (strangers' heartbeats
syncing with no professional present). That version is not the design. The design
stages entrainment so the risk is managed, not avoided:

- **The consumer product is single-user.** No group entrainment at all. A person, a
  sensor, a story. Zero group risk.
- **Group entrainment is a facilitated feature.** It only exists in the B2B
  instrument, in a controlled session with a qualified professional present and
  responsible. The game proposes; the facilitator disposes.
- **The coerced-entrainment detector** offers a legitimate exit (the Spark role) when
  someone is being swept in against their will.
- **Same-room, local, opt-in.** Not strangers on the internet — a group a facilitator
  has assessed, in a controlled setting.

**Sequencing:** the first entrainment market should be *lower-acuity* groups (burnout,
chronic stress, high performers) where the risk is lower and the evidence can be
built safely — then graduate to trauma populations once the safety architecture is
proven. This is both the responsible path and the better business path (the NeuroFit
playbook: start with the easier, less-litigious market, build the evidence, then
expand).

**Risk/reward read:** the reward (entrainment as the category-defining feature, the
research contribution, institutional credibility) is real and large. The risk is real
and asymmetric. The resolution is not to abandon entrainment — it is to relocate it
to where it is safe: facilitated, staged, and never autonomous with a vulnerable
population.

---

## 11. Go-to-market: B2B-first

### The flywheel

```
Sell to practitioners → they use it in real sessions
        → they give you clinical feedback + session data (consented)
        → you run studies, publish, build credibility
        → credibility sells more practitioners (and later, consumers)
        → more usage → more data → better model → better product
```

### The wedge

Practitioners won't buy a "biofeedback platform." They'll buy a tool that makes them
better at their job: **you already have trained judgment; this gives you a sense you
don't naturally have.**

Wedge features: live session view, session recording and notes, modality-agnostic,
privacy-preserving local-first.

### The research engine (the real moat)

- Consented session data with real clinical context.
- Validation studies (does the wearable's signal match facilitator observation?).
- Efficacy studies (does live biofeedback-informed pacing regulate clients faster?).
- The coerced-entrainment detector (novel research).

### The sequencing to B2C

1. B2B instrument — facilitator in the loop.
2. Supervised consumer mode — remote human or the client's own practitioner
   reviewing sessions.
3. Self-guided consumer mode — lower-acuity use, practitioner network as
   referral/oversight.

### The honest risks

- B2B is a slower, smaller market.
- Practitioners are discerning and busy; the instrument must be less work than not
  using it.
- Need the clinical/regulatory posture early (wellness vs. medical device, IRB).

---

## 11b. Neuro-health expansion (long-term brain health)

### The honest framing: prevention, not treatment

Exosoma cannot treat, slow, or reverse neurodegenerative disease. There is no
evidence that biofeedback, entrainment, or narrative games do that. The defensible
position is **prevention and risk-reduction** — a space that is genuinely
evidence-backed and commercially significant. Anyone claiming a treatment effect is
selling snake oil, and in this domain one overclaim is fatal.

### The evidence that supports a prevention play

1. **HRV is a real biomarker of brain health.** A 2025 study found cognitive decline
   progresses 3–3.5 years faster per decade in people with low HRV (low RMSSD and
   HF-HRV). A 2025 review (Progress in Brain Research) found a moderate connection
   between higher HRV and improved cognitive/behavioral outcomes across
   neurodegenerative diseases. HRV is not just a stress metric — it is a
   window into brain health and a biomarker associated with cognitive
   trajectory. *(The association is observational — Whitehall II, 2024, n≈2,700
   — and no trial shows that raising HRV improves cognition. Whether HRV is
   a modifiable risk factor is precisely Exosoma's research question, and
   should be claimed as a question, not a fact.)*

2. **The vagus nerve is the mechanistic link.** The vagus is central to both
   autonomic regulation (what Exosoma trains) and neuroinflammation (a driver of
   AD/PD). Vagus nerve stimulation (VNS), including non-invasive transcutaneous
   (tVNS), is being studied for AD/PD: a 2025 systematic review found VNS modulates
   neuroinflammation with short-term cognitive improvements in AD; a 2022 trial found
   tVNS improved cognition in mild cognitive impairment (3.2-point MoCA gain vs 0.3
   sham). **The key insight:** Exosoma's core mechanism — training the autonomic
   nervous system via breath, HRV, and entrainment — is the *non-electrical* cousin
   of VNS. It activates the same vagal pathway without a device. Exosoma is "vagal
   training" for brain health.

3. **Multidomain lifestyle intervention is the proven prevention model.** The FINGER
   trial is the landmark: a multidomain lifestyle intervention (diet, exercise,
   cognitive training, vascular risk monitoring) improved cognitive performance 25%
   more than control (primary endpoint: NTB z-score), with 83% greater improvement
   in executive function and 150% faster processing speed; a pre-specified analysis
   found no memory effect. Now scaled globally (WW-FINGERS). *(Corrected 2026-09:
   an earlier draft cited "30% lower risk of cognitive impairment at 2 years" —
   that figure is not a FINGER finding.)*
   **The strategic opening:** FINGER proves multidomain intervention prevents
   cognitive decline, but it is a clinical trial with heavy human supervision — not
   scalable. Exosoma's narrative + biofeedback + engagement engine is a *scalable*
   delivery vehicle for exactly the kind of multidomain intervention FINGER
   validated. The pitch: **FINGER's evidence, delivered at consumer scale.**

4. **Neurofeedback (EEG) shows promise but is not yet conclusive.** Reviews of EEG
   neurofeedback for MCI/dementia show improved cognitive scores in most studies, but
   RCT data is scarce and evidence is "inconclusive." This is the weakest link — the
   Muse S Athena's neurofeedback angle is promising but not yet proven. Do not build
   the product on it.

### Three tiers of opportunity

- **Tier 1 — Brain-health wellness (credible, near-term).** Position Exosoma as a
  brain-health tool: HRV training, stress reduction, sleep, cognitive engagement —
  all evidence-backed for *maintaining* cognitive health. The honest, defensible
  position. The "long-term neuro health" play.
- **Tier 2 — At-risk prevention (the FINGER alignment).** For people at elevated
  risk (family history, ApoE4 carriers, high CAIDE risk score), Exosoma is a scalable
  delivery vehicle for multidomain lifestyle intervention. The FINGER evidence gives
  credibility. A prevention play for a defined at-risk population — not a treatment
  claim.
- **Tier 3 — Neurodegenerative disease (research/adjunct only, far-term).** For
  diagnosed AD/PD, Exosoma is at most an *adjunct* to care — supporting quality of
  life, stress, sleep, and engagement — never a treatment. A research/validation path
  (like the fMRI layer), not a product claim. The furthest-out and most regulated.

### The honest risks

- **The regulatory cliff.** The moment you mention "Alzheimer's" or "dementia,"
  you are in medical-device territory. The wellness-vs-medical decision becomes
  critical. You can be a brain-health *wellness* product or a *medical* product —
  not both, and the medical path is years of trials and FDA/CE.
- **The overclaim trap.** This is where wellness products die. One "we prevent
  dementia" claim and you are done. The positioning must be scrupulously honest:
  "supports brain health," never "prevents dementia."
- **The evidence gap.** Neurofeedback for cognition is promising but inconclusive.
  Do not build the product on it.

### The bottom line

Exosoma's neuro-health angle is real and strategically valuable — but only as a
**prevention/wellness** play, not a treatment play. The strongest positioning is the
**FINGER alignment**: Exosoma as a scalable delivery vehicle for the multidomain
lifestyle intervention FINGER proved works. The vagus-nerve mechanism (Exosoma as
"vagal training") is the scientific throughline. The honest boundary: **brain-health
wellness now, at-risk prevention next, neurodegenerative disease as a far-term
research/adjunct path — never a treatment claim.**

### Children & intergenerational (GenWell-BRAVE / INTEGRITY alignment)

**What these trials are.** INTEGRITY is an intergenerational intervention to reduce
frailty in older adults. GenWell-BRAVE is a trial-within-a-trial, an ancillary of
INTEGRITY — a FINGERS Brain Health Institute network project (The George Institute
for Global Health + UNSW, Greater Sydney). It brings older adults (65+) and preschool
children (3–4) together for 20 weeks of group sessions (1× 2hr/week) targeting
physical activity, cognitive engagement, social engagement, and healthy diet — with
the intervention arm adding positive-mental-health activities (mindfulness,
gratitude, savouring). Primary outcome: cognition in older adults (NIH Toolbox).
Secondary: **emotion regulation in children**, plus feasibility/adherence/
acceptability. Feasibility pilot, 40 participants, data collection ongoing, ends 2026.

**The fit for Exosoma.** This is the natural extension of the neuro-health work:

- **The child side is the natural fit.** Exosoma's core — narrative + biofeedback +
  entrainment, delivered as play — is exactly the engagement that works for children.
  Kids don't do "group somatic therapy"; they play. The game-as-Trojan-horse
  principle (regulation as a byproduct of play) is even more true for children. And
  the GenWell-BRAVE child outcome — emotion regulation — is precisely what Exosoma
  trains.
- **The intergenerational angle is a differentiator.** Exosoma's entrainment layer
  could power the *shared* experience: an older adult and a child entraining
  together — heartbeats converging across generations. A beautiful, emotionally
  resonant version of the Drift, and the kind of thing that generates press and
  research interest. Social engagement is also a FINGER domain, so it is
  evidence-aligned.
- **It is a research/partnership path, not a near-term product.** The realistic play
  is to partner with the George Institute / UNSW / FINGERS network to pilot Exosoma
  as the engagement/delivery layer in a future intergenerational trial. That gives
  research credibility, a defined population, and a path into the FINGERS ecosystem.

**The honest caveats.**

- **Children's biofeedback is a different regulatory and ethical space.** Consent is
  parental, the data is more sensitive, and the regulatory line (wellness vs. medical
  device) is sharper for minors. The trauma-sensitive core applies differently — a
  child's nervous system is developing, and the safety architecture needs pediatric
  review.
- **The evidence for biofeedback in children is thinner than in adults.** HRV
  biofeedback has strong adult evidence; the child literature is smaller and less
  conclusive. The GenWell-BRAVE child outcome is a *secondary* outcome — the trial
  is powered for adult cognition. The child-side evidence needs its own validation.
- **The child side is the harder sell commercially.** Parents are cautious about
  biometric devices on children; schools are a slow, regulated channel. The adult
  side (dementia prevention) is the more commercially tractable market. The child
  angle is more of a research/impact play than a near-term revenue play.
- **The intergenerational framing is the strongest version.** Rather than "Exosoma
  for children" (a hard sell), the pitch is "Exosoma as the shared engagement layer
  for intergenerational brain-health programs" — which is what GenWell-BRAVE /
  INTEGRITY actually are. More defensible and more differentiated.

**Strategic read.** This is a real opportunity, but a **far-term research/partnership
path**, not a near-term product. The strongest framing is not "Exosoma for kids" — it
is **"Exosoma as the engagement and entrainment layer for intergenerational,
FINGER-aligned brain-health programs."** That connects the child side (emotion
regulation) to the adult side (dementia prevention) through the shared entrainment
experience, and plugs Exosoma into the FINGERS research ecosystem. The honest
sequencing: the **adult brain-health wellness product comes first** (commercially
tractable, evidence-backed), and the **intergenerational/child angle is a research
partnership** that builds credibility and impact — not a standalone product. The
entrainment layer is the bridge: it is what makes the intergenerational shared
experience possible, and it is the thing no competitor has.

---

## 12. Competitive landscape (NEUROFIT baseline)

NEUROFIT is the market baseline: app-only, camera-HRV, self-directed, general
somatic stress relief. It validates the market and the core loop, and shows the
ceiling of the pure-B2C, no-hardware, no-facilitator approach.

| | NEUROFIT | Exosoma |
|---|---|---|
| Category | Wellness utility | Game + therapeutic instrument |
| Market | B2C mass-market stress | B2B facilitator instrument → B2C |
| Engagement | Transactional (measure → act → number) | Narrative (world, mystery, Fragment, return) |
| Facilitator | None (self-directed) | Qualified practitioner in the loop |
| Sensing | Camera HRV | Staged: wearable → EEG → haptics |
| Modality | General somatic | Trauma-sensitive, TCTSY-grounded, multi-modality |
| Multi-user | None | Entrainment as gameplay, not group therapy |
| Trauma framing | Explicitly therapeutic | Playful cover, trauma-sensitive core |
| Retention | Habit loop, numbers | Story, community, mystery |
| Evidence | Self-reported marketing stats | Consented session data + validation studies |
| Clinical posture | Wellness (explicitly not medical) | Trauma-informed, clinical-intended (posture deliberately undecided — §11) |
| Word-of-mouth | "Reduced my stress" | "You have to sync heartbeats to open the door" |

**The strategic thesis:** NEUROFIT owns the utility layer. Exosoma owns the world
layer. The game is the moat, the narrative is the retention engine, and the
trauma-sensitive core is the thing that keeps it honest. Win the practitioners,
publish the evidence, and the B2C layer becomes a conversion of an audience that
already trusts the method.

---

## 13. Team, deliverables & budget (6-month PoC)

**Founder profile (drives the team shape):** qualified TCTSY facilitator; qualified
enterprise and software architect with 30 years' experience; neuroscience research
background specialising in entrainment. The founder covers the trauma lead, the
architect, and part of the biomed lead (entrainment domain expertise).

### PoC success criteria (what "workable" means)

1. **The closed loop works** — sense → model → regulate, with a real facilitator
   and a real wearable, actually shifts a nervous system.
2. **The game engages** — a playable slice: one Resonance Gate, one Spark, one
   Ritual. Enough to prove the "fun" is real.
3. **The sensing is valid** — the wearable's state classification matches
   facilitator observation (the validation study).
4. **A small pilot** — 2–3 real practitioners use it in real sessions and give
   feedback.

Out of scope for the PoC: the full world, the blended-world layer, EEG, haptics, B2C. The PoC is
Layer 0–1 (no hardware → one wearable) plus a playable slice of the game.

### Team structure

| # | Role | FTE | Timing | Core responsibility |
|---|---|---|---|---|
| 1 | Product lead / producer | 1.0 | Full 6 months | Scope, roadmap, integration |
| 2 | Trauma lead (founder) | 0.4–0.5 | Front-loaded, then iteration | Clinical, TCTSY, safety, session design |
| 3 | Biomed lead | 0.3–0.4 | Front-loaded, then validation | Physiology, sensing validity, signal processing |
| 4 | Narrative lead | 0.4–0.5 | Front-loaded, then lighter | World, story, three-act mystery skeleton |
| 5 | Game designer | 1.0 | Full 6 months | Mechanics, playability, the "fun" |
| 6 | ML / data scientist | 1.0 | Full 6 months | Personal model, state classification |
| 7 | Architect (founder) | 0.3–0.5 | Front-loaded, then support | Systems, local-first, data pipeline |
| 8 | Engineer | 1.0–2.0 | Full 6 months | Build (app, wearable integration, game) |
| 9 | UI/UX lead | 0.5–1.0 | Full 6 months | Facilitator session view, game UX |
| 10 | Research coordinator | 0.3 | Mid, then full for pilot | IRB, consent, study design, data governance |
| 11 | Regulatory + legal (consultants) | 0.1 | Early, then as needed | Wellness-vs-medical, consent, liability |

**Hired FTE:** ~5.5–6.5 (founder's three roles are not hires). The founder's
architecture and entrainment expertise remove the need for a separate architect hire
and lighten the biomed lead.

### The four roles beyond the founder's six

The founder proposed six roles (trauma, biomed, narrative, architect, engineer,
ui/ux). Four more are needed:

1. **Product lead / producer** — holds the 6-month scope and keeps the clinical,
   game, and tech threads from diverging. Without it, the PoC becomes six parallel
   projects that don't integrate. Hire first.
2. **Game designer** — distinct from narrative lead. Makes the world *playable*:
   the mechanics of the Resonance Gate, Spark, Ritual, difficulty curve, game feel.
   A game that's secretly therapy and doesn't work as a game fails at both.
3. **ML / data scientist** — the moat. The personal nervous-system model (state
   classification, personal baseline, dysregulation detection). Not the architect's
   or engineer's job.
4. **Research coordinator** — the B2B thesis. IRB, consent, study protocol, data
   governance. No validation study, no credibility wedge.

Plus part-time/consultant: regulatory/compliance (wellness-vs-medical decision),
legal (consent, liability), signal processing (fold into biomed + engineer).

### Budget (AUD, 6 months)

**Lean** (1 engineer, part-time leads, off-the-shelf wearables): salaries $330–420k
(5.5–6.5 hired FTE), hardware $20–40k, legal/regulatory/IRB $15–30k, contingency 15%
→ **~$420–565k**.

**Fuller** (2 engineers, more full-time, EEG/haptics prototypes): salaries
$480–590k, hardware $40–80k, legal/regulatory/IRB $30–50k, contingency 15% →
**~$630–830k**.

The lean scenario is the honest starting point. EEG/haptics is a Layer 3 concern and
does not belong in a 6-month PoC. The founder covering architect + part of biomed
lead reduces the lean budget by roughly $70–90k versus a fully-hired team.

### Phasing

- **Months 1–2 (design):** product lead, trauma, biomed, narrative, game designer,
  architect. Define scope, closed-loop spec, game slice, validation protocol. Start
  IRB. The worldbuilding gets its work done here.
- **Months 2–4 (build):** engineer, ML/data scientist, UI/UX, game designer. Build
  the loop, the model, the playable slice. Biomed validates sensing.
- **Months 4–6 (pilot):** research coordinator runs the pilot. Trauma and narrative
  leads iterate on feedback. Product lead holds integration.

### Cut order (if budget is tight)

1. Narrative lead → part-time contract.
2. Engineer → 1.0 (the founder's architecture covers the senior-engineer role).
3. Regulatory/legal → defer.
4. **Don't cut:** ML/data scientist, game designer, product lead.

### The non-negotiables

- **Product lead is not optional** — the integration role turns six good people into
  one working product.
- **ML/data scientist is the moat** — the personal nervous-system model is the
  defensible advantage.
- **Game designer is the "fun"** — a game that's secretly therapy and doesn't work
  as a game fails at both.
- **Research coordinator is the B2B thesis** — no validation study, no credibility
  wedge, no B2C conversion.
- **The founder's architecture + entrainment expertise is a real asset, not a
  discount** — it removes a hire and informs the coerced-entrainment detector, but
  the founder cannot also be the product lead. Those are separate jobs.

Full per-role deliverables in team-budget-deliverables.md.

---

## 14. Open questions / next steps

1. **Wellness vs. medical device** — the regulatory posture decision, made early.
2. **Clinical collaborator** — a trauma-informed clinician and TSY-trained
   collaborator from day one.
3. **Game designers** — the "fun" has to be real; need game craft, not just clinical
   and engineering.
4. **Validation study** — Layer 0/1 sensing against a reference device.
5. **The paper prototype** — one person, one wearable, one week, a human acting as
   the model. Does the loop actually regulate?
6. **Pilot practitioners** — one or two trusted fellow practitioners, watch how they
   use it.
7. **The coerced-entrainment detector** — the research program for the multi-user
   layer.
8. **IRB / research ethics framework** — for any study.
9. **Probe program (live, 2026-09)** — probe 1 (stillness: breath-in-IMU YES at
   0.167 Hz / 12.3% PSD; BCG honest-null) and probe 2 (head-turn: RMSSD 28→105–135 ms
   sustained 3–4× rise, HR-dissociated, vagal-specific, n=1 caffeinated) are done;
   queued: rested-baseline replication series, symmetric L/R head-turn with genuinely
   spatial cues (pitch-only tones get re-interpreted), instrumented listening session
   (delivery-vs-reception contrast using the narrator corpus), EDA leg (E4/BITalino),
   ECG-derived-respiration cross-check, cortisol saliva-ELISA session-boundary
   labels.
10. **The metabolic/context layer build-out** — Libre 3 Plus + Juggluco LAN ingest →
    CGM as confound-control channel in the session model; facilitator wears the same
    stack. Then the channel-combination model work (identifiability logic) on top of
    the labeled store.

---

*This document is a working draft. The concept is provisional and the design will
evolve with validation, clinical input, and game-design iteration.*
