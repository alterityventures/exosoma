# EXOSOMA — Narrative Voice, Ritual Container, and the Lineage Claim

**Status:** Working draft v1
**Date:** 2026-09-16
**Context:** born from the founder's year in The Mythic Body (Josh Schrei,
The Emerald podcast) and a lifetime of mythology, philosophy, divinatory
practice, and sacred/devotional text study, plus the founder's own writing
practice — and years of LIVED container work: Theravada and Zen sanghas,
intentional communities, long silent retreats, meditation and chi gong,
shared-ritual creation (see §7). This document is the style-guide seed for the narrative voice AND
the missing half of the safety architecture: the ritual container.
**Companions:** exosoma-design.md (world/safety), roadmap.md (content model),
review-2026-09-15.md (build states), wider-path-review.md.

---

## 1. The register

Seven words specify the voice: **immersive, ritualistic, devotive, somatic,
mythological, liminal, threshold-crossing.**

The narrator's register is **invocatory, not expository** — oral, rhythmic,
repetitive, in the lineage of invocation rather than prose-with-adjectives.
"99% of human tradition has been conducted through the medium of oral
invocation" (Mythic Body course framing). The sound channel is not
decoration; it is the lineage. Chant, drum, call-and-response, breath paced
together — invocation is the oldest entrainment technology, and the voice
of the world speaks in it.

What this means concretely for the build:
- The narrator's lines are written for the EAR, not the eye: short lines,
  repeated cadences, sound-paired phrasing.
- The guardrail stays exactly as built (never commands, never judges, never
  clinical) but the templates upgrade from "warm sentences" to invocatory
  forms: blessing, invitation, witness, threshold-marking.
- The LLM voice (gemma, voice-only, never decisions) renders in this
  register; the deterministic templates set the register floor.

### First hardware evaluation (2026-09-20, founder, verbatim)

"the content needs a bunch of work, and ava's voice is bad, but the whole
speaking while you can hear the world / hearing but not through your ears
is great"

**What this establishes:**
- **The channel is VALIDATED.** Bone-conduction speech with ears open is
  the right primary channel for the narrator — the "hearing but not
  through your ears" property is not a compromise, it is the register:
  the world speaks from inside, the room keeps its seat. This is now a
  design decision, not a hypothesis.
- **The content is placeholder-grade and the founder knows it** — as
  always intended, the register comes from the founder's writing (§7:
  the register cannot be delegated). The test lines were assistant-
  written scaffolding, not the voice.
- **Ava (macOS TTS) is rejected** as the rendering voice. Options for the
  real voice, in order of register-fit:
  1. gemma local with a better TTS front-end (the LLM renders text,
     a separate local TTS speaks it — voice selection is a free
     parameter to audition)
  2. Piper (local, open, decent voices, runs on this machine)
  3. macOS premium voices (much better than Ava; still closed-ish
     but zero cloud — 'say' stays local)
  4. Founder's own recorded voice for the core template lines — the
     most on-register option for n=1 and the trust conversations;
     synthetic voice only for generative/dynamic content later
- **Hardware path proven end-to-end:** narrator text → say → default
  output → Shokz → skull. Any TTS front-end swap is config, not
  architecture.

## 2. The structure: rites of passage, not story acts

The three acts (Signal / Resonance / Reveal) are van Gennep's rites of
passage:

| Rite | Act | What happens |
|---|---|---|
| Separation | **The Signal** | the world calls you out of the ordinary; you cross the first threshold |
| Liminality | **The Resonance** | the between-space: co-regulation, group entraining, Turner's communitas; the work happens HERE |
| Incorporation | **The Reveal** | you return changed; the threshold closes; the world healed and so were you |

This is not decoration; it is the formal grammar of the whole experience.
Threshold-crossing becomes the literal design language of the
blended-world layer (exosoma-design.md §7): state transitions are rites,
visual components are threshold markers, the session itself has an opening
invocation and a closing dismissal.

**And the structure is the first safety feature** — see §4.

## 3. The pillar mapping (Mythic Body → Exosoma)

| Mythic Body pillar | Exosoma system |
|---|---|
| Mythos (myth as somatically enacted, not read) | The Fracture lore — the world's story is enacted through the body's state, never told at it |
| Ritual repetition (daily practice) | The direct layer / daily practice; the pacing mechanics ARE the ritual rhythm |
| Oral invocation | The narrator (voice-only LLM, guardrail'd invitational) |
| Nature immersion | Layer 0's floor: land, camera breath, no hardware required |
| Communitas / shared story | The dyad, the facilitated group, the session circle |
| Threshold exploration | The blended-world layer (AR/VR/HUD, state-gated) |

## 4. The container — ritual work necessitates boundaries

**The principle:** entrainment mechanics without a container are raw
influence, and people correctly read them as scary. The same mechanics
inside a well-made container are the oldest co-regulation practice humans
have. The container is not a compliance feature — it is what makes the
work SAFE in the ritual sense, the sense traditions have always
understood, and the clinical sense maps onto it almost one-to-one.

**Two vocabularies, one functional layer:**

| Clinical / regulatory expression | Ritual expression |
|---|---|
| Session boundaries (fixed start/end) | The rite opens with invocation, closes with dismissal |
| Informed consent | Entering the circle knowingly; the threshold is named |
| Opt-out always available | Leaving the circle is always a valid move (never failure) |
| Facilitator gating (L2+) | The ritual holder — a human who holds the boundary |
| Data minimization / erasure on exit | What is shared in the circle stays in the circle |
| Reversibility / no failure states | The rite asks, never compels; no wrong way to be |
| Intensity clamps, rate limits | The container holds; the fire is bounded |

**Design consequence — the session IS a rite:**
1. **Opening invocation.** Every session, every mode, begins with a spoken/
   shown threshold-marking. The world greets; the boundary is drawn. Nothing
   regulates before the opening completes.
2. **Closing dismissal.** Every session ends with an explicit return: the
   threshold closes, the world releases you. No regulation continues after
   the closing. This is the ritual form of "stop all outputs" — and it is
   also what the trauma literature calls containment (the session frame in
   TCTSY/SE: structured beginning, structured ending).
3. **Bounded time.** Sessions have a natural span the world honors; the
   world never seeks to extend the rite indefinitely.
4. **The holder.** In facilitated sessions, the facilitator is the ritual
   holder — their override IS the tradition's holder authority, not a
   clinical instrument panel. [DESIGNED — the dash override is not built
   yet; see review-2026-09-15.md P1]
5. **The way out is sacred.** The opt-out beat is not an error state; it is
   written INTO the rite (the door you came in by is part of the circle's
   architecture). Dysregulation is honored as "not now," never "wrong."
6. **What crosses the threshold is minimal.** Data minimization (only
   derived state leaves a node; erasure on exit) is the ritual rule that
   what is spoken in the circle is not carried out of it. The privacy
   architecture and the ritual ethics are the SAME design decision.

**Why this resolves the "scary" feedback:** the flinch was to
surveillance-and-control framing — "a system detects your state and drives
you toward convergence." Inside the container: "we breathe together in the
rite, the holder holds the boundary, you may leave at any moment, the
closing releases you." Same physiology, opposite story — and the consent/
opt-out/erasure machinery (already in the docs and partly in the build) is
what makes the story TRUE rather than nice.

## 5. The lineage claim (positioning)

Exosoma is **ritual technology, not biofeedback gamification.** The honest
line: this is the oldest co-regulation practice humans have — invocation,
shared rhythm, threshold-crossing — instrumented, consented, reversible,
and held. The entrainment mechanics are never named to users as
"entrainment"; the world speaks in rite and invitation. The
coerced-entrainment detector (research-precis 2.2 → roadmap Phase 2)
remains underneath as the safety layer: the container's deepest guarantee
is that the system can detect when someone is being swept rather than
choosing — and offer them the door.

**The neuroscience genealogy (2026-09-16):** the contemplative-practice
literature (Lutz/Davidson et al. — research-precis.md §5) established
that the practices the founder trained in are measurable attentional and
emotional regulatory regimes: self-induced gamma phase synchrony in
expert meditators, interoceptive insula engagement, trainable attention.
The lineage claim is therefore not poetic — the mechanism Exosoma
instruments (rhythm, breath, shared attention changing physiological
state through practice) is one contemplative traditions already
developed, documented in the contemplative-neuroscience canon. And the
"why instrument the rite?" question has standing precedent: the
Davidson model is measurement of held practice WITH practitioners, by
consent — the exact trust posture of the container.

The differentiation against every competitor in the corpus: they have
content or they have hardware; none of them have a container. Lumi Nova has
clinical standing without a ritual; Betwixt has narrative without the body;
HeartMath has the body without the story; NeuroFit has neither. The
container (clinical + ritual, one functional layer) is unoccupied ground —
and it is the thing a year of Mythic Body work actually trained.

## 6. The entrainment reframe — UNPARKED

The entrainment-messaging item parked in review-2026-09-15.md ("a little
scary" feedback) is resolved BY this document, not by softer adjectives:

1. Users are never told they are being "entrained"; the mechanics are
   dressed as shared ritual (breath together, voice, the world's rhythm).
2. The invitational core is the container: consent at entry, opt-out as a
   sacred door, closing dismissal, facilitator as holder.
3. The coerced-entrainment detector is the container's enforcement layer —
   the difference between communitas and capture, made measurable.
4. The trust conversations with TCTSY/SE colleagues (wider-path-review.md
   move 2) should present the MECHANIC inside the container framing —
   "held, bounded, reversible shared-ritual work" — and watch whether the
   flinch recurs. Prediction: it does not, or is greatly reduced. If it
   still does, the pushback is about instrumenting ritual at all, and that
   is a deeper objection worth hearing on its merits.

## 7. Personnel consequence

Narrative lead = founder (team-budget-deliverables.md §3.4). Thirty years
of source material, a year of Mythic Body training, and an established
writing practice. The role budgeted at 0.4–0.5 FTE hire converts to:
founder (voice, lore, ritual design) + an editor for craft tightening —
never a ghostwriter. The register cannot be delegated; it can be refined.

**The founder's practice lineage (2026-09-16, added):** the container in
§4 is not theorized — it is lived. Years in both Theravada and Zen
sanghas (the word "sangha" IS communitas — community of practice); years
in intentional communities creating shared rituals (ritual design as
authorship craft); long silent retreats (the most rigorous container
built: bounded time, held space, the bell as threshold marker, noble
silence as a bounded mode, the teacher as holder, the standing right to
leave); meditation and chi gong as somatic practice lineages (breath
pacing as practice, not mechanism). Design consequence: the retreat
container is the reference implementation for the session state machine
(open question §8.1) — the bell, the scheduled sit, the closing verse,
the held boundary are concrete patterns, not metaphors. Credibility
consequence: the trust conversations (§6) are held by someone who speaks
container from inside the traditions the facilitators themselves come
from — a fellow practitioner, not a tourist. The honest caution stands
(§8/§6): having lived containers is not the same as instrumenting one —
the trust conversations test exactly that boundary, and the deep lineage
makes the test MORE credible, not less, because the question "why
instrument the rite?" gets asked and answered by someone who knows what
the un-instrumented rite is worth.

## 8A. The world rendered — narrative as A/V/h components (2026-09-17)

The founder's extension: the narrative layer out via **audio, video,
haptics — world-building as generated A/V/H components**, not just
prose-to-voice. This is the blended-world layer's content pipeline named
concretely.

**The rule extends cleanly** (§1's rule was "LLM renders, never selects,
never times"; the A/V/H extension adds "and it renders through modality
renderers, never raw"):

| Class | Carrier | LLM role | Rule |
|---|---|---|---|
| Meaning-carried (narrative, MOVEMENT cues, breath *invitations*, invocation/dismissal) | language | IS the output device (existing narrator) | renders only; policy selects |
| **Ambience-carried (NEW: soundscape, imagery, haptic weather)** | audio/video/haptic textures | **PROMPTS the renderers** | renders only; deterministic player holds the loop |
| Timing-carried (pacer cadence, beat-pairs, pulse trains, alternation) | the clock | NEVER | metronomes are code, never a language model |

**The ambience-carried class is the new middle ground:** the LLM
translates state-band + narrative moment into a *prompt* for a
generative renderer, and the renderer's output loops under the
deterministic session clock. The world's weather changes with the
session's weather — generated, state-mirroring ambience: a shore that
calms as you settle, a forest that stirs as you activate. This is
"the world breathes with you" made visual and audible, and it keeps the
guardrail structure: the LLM proposes ambience, the policy permits it,
the deterministic envelope (fades, bounds, session clock) delivers it.

**Renderer candidates (all local/open — local-first stands):**
- **Audio:** Stable Audio Open (open weights, 44.1kHz stereo, ~47s
  ambience/soundscape clips, fine-tunable — generate the world's
  ambient beds offline, loop live under the session clock). Music/song
  generation stays parked (wrong register for a rite; ambience is the
  lane).
- **Video:** open-weight text/image-to-video has matured (Wan 2.2
  TI2V-5B ~24GB for 5s 720p; LTX-2.3 first open model with native
  synchronized audio, distilled build ~12-16GB, seconds-fast, Q4 GGUF
  ~10GB). All clip-length (~5-10s) — right shape for LOOPED THRESHOLD
  IMAGERY (a threshold vista that plays behind the rite), not for
  continuous live scenes. Closed frontier (Sora/Kling/Veo) stays
  ahead on quality; open weights suffice for ambient loops, and the
  licensing is honest (Wan 2.2 Apache 2.0; LTX-2 free under $10M
  revenue).
- **Haptic:** the LLM maps narrative moments to haptic "weather"
  (a pulse under the threshold crossing, the world's touch at the
  invocation) — rendered through the same Haptic/beat-pair devices,
  envelope-bound by the session clock.
- **Hardware note:** this is the first workflow that hits the 16GB
  wall — video renderers want 10-24GB VRAM. The deferred
  used-Mac-Studio box (or the Framework/Strix Halo Linux box) is the
  world-rendering rig when this lane activates; the beat-pairs and
  ambience-audio lanes run on existing hardware first.

**Register discipline extends to renderers:** generated ambience is
still the world speaking — invitational textures, no faces, no
narrative-jump-scares, no content that judges (the §1 guardrail,
applied to what is SEEN and FELT, not just said). The container's
opening/closing rules apply to every rendered layer (all ambience
fades in with the invocation, out with the dismissal).

**Staging:** ambience-AUDIO first (cheapest, strongest fit — the
world's sound responding to state is the core "world breathes" loop),
then haptic weather (already-built devices), video loops last (the
wall + the rig + the blended-world design question §8.4).

## 8. Open questions

1. Does the opening invocation / closing dismissal live in the narrative
   templates, the policy layer (a session state machine), or both? (Policy
   layer = the SafetyGate P1 item gains a ritual-shaped first use case:
   gate = nothing before invocation, nothing after dismissal.)
2. What does the solo/daily-practice container look like when there is no
   human holder? (Time-bounds + the world-as-holder pattern must carry the
   boundary alone — needs careful design, possibly the first thing to
   user-test in the trust conversations.)
3. How does the container translate to the phone testbed's minimal
   sessions? (Probably: a one-line opening/closing even there.)
4. The blended-world layer's threshold markers (AR/VR/HUD) — design
   language per exosoma-design.md §7, now informed by rites-of-passage
   grammar.

---

*The one-line synthesis: the world does not regulate you; the world holds a
rite, and you are free to cross the threshold or walk back out — and the
whole architecture, from data minimization to the override, is what makes
that sentence true.*