# Exosoma — Research Arm: Framing & Mission

A charter for the research track that sits *alongside* the Exosoma product
loop. The research arm is where the speculative, the longitudinal, and the
cross-reality questions live — kept rigorously distinct from the consumer
output surface because the two carry different ethics, consent, and
regulatory postures.

Companion to `exosoma-design.md`, `output-modality-map.md`, and the
architecture docs. If any statement here later conflicts with the design
core, the design core (invitational, mirror-not-judge, local-first, drug-free
loop) wins.

---

## The core architectural claim this arm rests on

The system has exactly two kinds of things:

- **SENSE** — inputs the system *reads*: biometrics (HR, HRV, EEG, EDA,
  breath), self-reports, and *any state the body is in, however it got there*.
- **REGULATE** — outputs the system *actuates*: breath pacing, binaural
  entrainment, narrative, haptics, (future) tVNS/tACS/TMS.

**Anything that shifts physiologic state via an administered agent — any
delivery route (nasal, oral, transdermal, IV) — is a SENSE input, never a
REGULATE output.** It produces a state the sensing layer reads and the model
classifies, exactly like a stress-task or a breath-hold. The endogenous loop
still does the regulating and stays invitational; nothing is imposed.

This keeps exogenous state-modulation coherent with the core rather than a
contradiction of it.

---

## Frame: NBIC convergence, in the clinical register

The research arm adopts the **NBIC-convergence** framing established by the
US NSF/DOC report, *Converging Technologies for Improving Human Performance*
(Roco & Bainbridge, 2002): the convergence of **N**anotechnology,
**B**iotechnology, **I**nformation technology, and **C**ognitive science,
oriented toward health, cognition, and the amelioration of age-related
decline.

Why this frame (and the deliberate rejection of the "transhumanist" label):

- It is a ~25-year, institutionally-backed, fundable agenda ("improving human
  performance and productivity, with proper attention to ethical issues and
  societal needs").
- It names the same territory — enhanced cognition, longevity, human-machine
  interface, brain-to-brain/group dynamics — without the sci-fi / enhancement
  baggage that raises a cautious eyebrow in a trauma-sensitive, clinical
  context.
- The report is a *vision document*, not an evidence base: used as a framing
  home for the agenda, never as a citation for a specific Exosoma claim.

The arm's actual direction is the **I+T (information + cognitive) + B
(biological-sensing) corner** of NBIC:

- **Entrainment** (cognitive science / C) — Curtis's research lane.
- **Biological state sensing** (biotech / B) — HRV, EEG, EDA, breath, and
  exogenous-elicited states read as inputs.
- **Cross-reality content** (information technology / I) — VR/AR/XR
  renderers that respond to the sensed state.

---

## Mission statement

> Exosoma's research arm investigates how converging biological sensing,
> entrainment, and cross-reality content can measurably improve human
> cognition, health, and well-being across the lifespan — pursued in a
> clinical register, with consent, screening, and facilitator oversight at
> every step, and de-risking the cross-reality scenarios of the product by
> grounding them in evidence rather than aspiration.

---

## Research themes (priority order)

1. **Entrainment as the mechanism.** Does rhythmic entrainment (sensory,
   respiratory, interoceptive, social) transferably regulate autonomic state
   and cognitive performance? The core mechanism; everything else hangs off
   it. MARCS-aligned.

2. **Exogenous-elicited state as input.** Does an exogenous modulator —
   delivered however — prime or accelerate the endogenous entrainment loop?
   Bounded to screened, consented, facilitator-mediated studies. Always SENSE,
   never REGULATE.

3. **Cross-reality responsiveness.** How do spatial/immersive renderers that
   respond to sensed state affect engagement, retention, and regulation vs.
   flat-screen? Informs the XR/CR direction without betting on any single
   platform (renderer built portable — WebXR/OpenXR — so VR or spatial-AR can
   slot in later).

4. **Longitudinal outcomes.** Sessions + self-reports (the labeled dataset)
   → effects on HRV trends, interoceptive accuracy, stress resilience,
   cognitive markers. Feeds the personal-model calibration path.

5. **Group / co-regulation.** Brain-to-body-to-body synchrony (the
   facilitator + participant dyad, later small groups) — the entrainment
   speciality extended to the co-regulation layer of the product.

6. **Sensory / embodied augmentation (the SENSE organ, expanded).**
   Exosoma's inputs are interoceptive and proprioceptive — the body's own
   language. What happens when we *expand the sense organs themselves*:
   wide-band exteroception (audio 5 Hz–50 kHz, RF, IR→UV, tens-of-km range),
   and *kinaesthetics for a remote environment* (teleoperated / embodied
   limbs, remote bodies, extended peripersonal space)?

   The question is **not** "can we build wider / farther detectors" — the
   hardware is cheap and largely solved (SDRs, photodiode arrays, IMUs). The
   research question is whether **an expanded or externalized sense field
   changes interoceptive self-regulation, body schema, agency, and the
   homeostatic loop itself**:

   - Does a broadened field become part of the self-model ("what I am")?
   - Does proprioception extend to a remote avatar / teleop limb?
   - Does novelty / bandwidth from a field the nervous system did not evolve
     for become an *arousal driver* — i.e., a sympathetic stimulus pointed at
     the very system we are trying to regulate?

   This is the point where expanded exteroception bridges back into the loop:
   it only matters to Exosoma insofar as the expanded field feeds back into
   the same self-referential, interoceptive regulator (e.g., a remote/ambient
   field envelope modulating the binaural/breath/narrative layer). Same
   guardrails apply: invitational, never an involuntary stimulus, and the
   body is embodied *somewhere it is not* — with the agency/consent surface
   (and immediate dual-use on teleoperation) that implies.

---

## Guardrails (non-negotiable)

- **Clinical register, not enhancement framing.** Screened, consented,
  facilitator-mediated, IRB/ethics-approved where human subjects are
  involved. No aspirational/lifestyle claims.
- **Endogenous loop stays untouched.** The consumer output surface remains
  invitational, mirror-not-judge, drug-free, and local-first. Exogenous work
  never reaches the output-modality map.
- **Exogenous = sense input, always.** Administered agents produce a state
  the sensing layer reads; they are never actuated by the policy.
- **Honest risk assessment over hype.** Unverified or weak claims are
  pushed back on or removed. The NBIC frame is a home for the agenda, not a
  substitute for evidence.
- **If a conflict arises with the design core, the design core wins.**

## Risk register — XR/CR, read both ways

"XR / CR" carries two senses, and the research arm must own *both*:

- **Extended reality / cross-reality** — the product direction. De-risk by
  keeping the renderer portable (WebXR/OpenXR) so VR or spatial-AR can slot
  in without a rebuild; don't bet on a single platform.
- **Existential risk / catastrophic risk** — the risk landscape of the
  converging-technologies territory itself. The same work that builds the
  product (entrainment + exogenous state-modulation + human-machine
  interface, cognition/longevity enhancement at scale) is a technology class
  with real catastrophic-risk dimensions: enhancement inequality, agency
  erosion, dual-use, and the erosion of the invitational / mirror-not-judge
  boundary at population scale.

The clinical register and guardrails above are therefore *not* ethics
theater — they are the de-risking of the catastrophic path. Rigor is the
point of the arm, not a constraint on it. The research arm explicitly owns
the question: how does this technology class, pursued responsibly, avoid
becoming a future that a "Understand"-style cognition-upgrade or a
group-entrainment-at-scale scenario would worry anyone (including the
people who built it)?

---

## Literature anchors (the theme-6 territory is established science)

Three mature literatures already occupy most of this ground. They are
referenced here as *fields to enter*, never as support for a specific Exosoma
claim — the arm must generate its own evidence.

**Sensory substitution & cross-modal plasticity.** The foundational line: a
sense can be re-expressed through another modality, and the brain rewires to
process it as if native. Bach-y-Rita's original tactile-vision work
(*Vision Substitution by Tactile Image Projection*, Nature 1969); the brain-as-
"task-machine" / metamodal / supramodal view that area function tracks the
*computation* not the *input modality* (Pascual-Leone & Hamilton, 2001;
Amedi et al.); and the 2023-25 line *explicitly* moving from substitution to
**sensory addition / augmentation / expansion** via haptics (Eagleman &
Perrotta, 2023) and exteroceptive→interoceptive substitution (Maimon, Wald,
Amedi et al., 2024 — "Enhancing interoceptive sensibility through
exteroceptive–interoceptive sensory substitution", Sci Rep). That last one is
the single most on-thesis paper for Exosoma: it directly couples expanded
exteroception to interoceptive change.

**Embodiment, extended proprioception, and teleoperation.** The sense of
ownership vs. agency vs. self-location dissociate; non-human artifacts can be
incorporated as a phenomenal extension of the self (tool-incorporation extends
peripersonal space, RHI for tool-wielding, teleoperator body-ownership).
Standardized embodiment measures exist (Peck-González-Slater), and robotics
teleop work foregrounds body-schema/ownership as the recruitment route for
telepresence. Anchors: Botvinick & Cohen (RHI, 1998); Ehrsson (2020);
Kammers et al.; the standardized avatar-embodiment questionnaires (Peck et al.,
2021); and the teleoperation-through-embodiment reviews (PMC7805894).

**Interoception, allostasis, arousal.** The loop-side of the question: does
non-evolved-bandwidth input up-regulate the nervous system processing it?
Active-inference / predictive-processing accounts frame interoception as a
hierarchical inference on ANS signals that guides regulation (Seth & Friston,
2016; Barrett); **allostatic interoceptive overload** is now named as a
process across psychiatric/neurological conditions (Biological Psychiatry
2024) — i.e., novelty/bandwidth/coordination-mismatch is itself a
dysregulation driver. This is exactly the "sensory flooding as an arousal
stimulus pointed at the very system we regulate" risk, and it validates the
guardrail (expanded sensing, but a *bounded, invitational* channel into the
loop — never a flood). Arousal shaping attention (Easterbrook 1959; Mather &
Sutherland) is the classical root of "novel bandwidth changes what gets
processed."

---

## Institutional relationships (2026-09-16 note)

**GCRI — Global Catastrophic Risk Institute.** The founder has worked
on-and-off over the past 1-2 years with GCRI's Executive Director Dr.
Seth Baum, assisting with tech strategy. Direct relevance to Theme 6 /
the XR risk register / the Superdark thread (the Antikythera/MIT Press
paper by Marek Poliks et al., associated with the New Centre for Research
and Practice, of which the founder is a member; Reza Negarestani is the
useful touchpoint — see philosophy.md §8 provenance):

- Baum's "Manipulating aggregate societal values to bias AI social
  choice ethics" (AI and Ethics, 2025) is the societal-scale version of
  the coerced-entrainment detector's dyad-scale question: authentic vs
  manufactured convergence, made measurable. The Exosoma safety
  architecture (container + detector) is a working, human-scale instance
  of the manipulation-detection problem his governance work theorizes.
- His 2024-2026 active agenda includes AI risk analysis, AI-cyber risk
  and governance commentary (Jul 2026), and democracy-and-GCR.
- Concrete move: a collaboration or co-authored commentary on measurable
  manipulation of autonomic state — dyad-scale exhibit (our rig) +
  societal-scale frame (his social-choice work). GCRI is the natural
  institutional anchor for the safety/demonstrate-and-defend line
  (wider-path-review.md Path 3), and the relationship is a warm
  channel, not a cold pitch.
- Honest caution: the association belongs in the research/governance
  lane; consumer-facing marketing keeps its distance from doom-adjacent
  framing.

## Open questions / to define

- **Where does exogenous work physically happen?** Likely a partner lab /
  clinic with appropriate governance, not the product.
- **Which cross-reality platform to standardize on?** Under active review
  (see `exosoma-architecture` / XR landscape) — leaning toward a portable
  WebXR/OpenXR renderer so VR or spatial-AR can slot in without a rebuild.
- **What is the first funded study?** Re-prioritized 2026-09 under
  B2B-facilitator-first: the natural first study is the DYADIC one —
  facilitator + client (two H10s, the dyad rig): does the facilitator's
  HRV trajectory lead the client's (lagged cross-correlation), and can
  coerced entrainment (rising synchrony + falling HRV + rising HR) be
  detected online? Directly feeds the B2B instrument and the
  coerced-entrainment detector. The exogenous-pairing study (does
  entrainment + sensed exogenous-elicited state improve interoceptive
  accuracy and HRV recovery more than entrainment alone?) remains the
  strong second candidate.
