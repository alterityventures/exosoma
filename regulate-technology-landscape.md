# EXOSOMA — Regulate-Technology Landscape (the output side)

**Status:** Working draft v1
**Date:** 2026-09-09
**Scope:** The "regulate" half of the SENSE → MODEL → REGULATE loop — the devices
and modalities that actively regulate the nervous system, rather than just read it.
Completes the closed feedback loop.

---

## 1. Why this matters

The sense side (Oura, Polar, Empatica, Muse, eSense, Galaxy Watch8) is well-mapped.
But the *intervention output* — the thing that actively regulates rather than just
reads — is a separate, crowded, and mostly-single-modality landscape. Exosoma
currently regulates via breath/movement/narrative (the software loop). Adding a device
output closes the loop from BOTH directions: it senses state AND acts on it.

The key strategic fact: **no device maker closes the loop.** Each does one modality
with thin software. None senses your state, decides what you need, and drives the
right modality. That closed-loop intelligence is exactly Exosoma's model.

---

## 2. The landscape, by modality

### Electrical — tVNS (transcutaneous vagus nerve stimulation)

**Pulsetto** (~$239–469, neck-worn, app-guided).
- Bilateral tVNS on the neck, 5 programs (stress/anxiety/sleep/burnout/pain), 9
  intensity levels. 100k+ customers, 20M+ stimulations *(vendor-claimed)*.
- A 2025 peer-reviewed study showed increased alpha-wave activity and blood-pressure
  support (single session, small).
- **Reviews split hard:** Wareable 4.5/5 (best-value entry point); WIRED 3/10
  ("Fizzy, Flawed" — the different modes all do the same thing, sessions only last
  minutes, placebo-ish). The hardware works; the software is thin.

**Nuropod / Parasym** (~$770, ear-clip taVNS on the tragus).
- FDA Non-Significant-Risk designation; 60+ studies with Harvard/UCLA/NHS; 45
  intensity levels; no app/gel needed; ~$100 off if you join their study.
- Claims 61% HRV improvement in a one-hour session and "2-4x greater parasympathetic
  activation than breathwork" *(vendor-claimed)*. Wareable 4/5: genuinely helps if consistent, but no
  sustained improvements after stopping.
- **Expensive but the most scientifically-validated consumer tVNS.**

**tVNS Technologies** (the "tVNS" brand).
- The only non-invasive VNS with EU-MDR Class IIa medical-device approval; targets
  the cymba concha (claims 100% vagal innervation vs 45% for tragus).
- **Clinical-grade, not a consumer play.** Nurosym is their consumer earpiece (~$870).

### Vibrotactile — Apollo Neuro (~$349 + $99/yr)

- Wrist/ankle/clip gentle patterned vibrations (not electrical).
- University of Pittsburgh double-blind RCT: ~11% HRV bump + better cognitive
  performance under stress *(single trial, company-affiliated — hedge when citing)*.
  "17+ studies" is vendor-counted.
- **The key fact: it does NOT measure your body — it stimulates it.**
- Reviews: sleep benefits are the most consistent real pattern; effects subtle and
  slow (~3+ hrs/day); ~10% find vibrations unpleasant. Most legitimately-researched
  consumer wellness wearable.

### Visual/tactile — EMDR bilateral stimulation

- **NeuroTek light bars** ($400–800 professional EyeScan units) + tactile pulsers
  (vibrating hand pucks, ~$35–120). Drive EMDR's bilateral stimulation (BLS):
  alternating left-right eye movement or tactile vibration at ~1 Hz.
- **The science** (PMC12641405): BLS during traumatic-memory recall decreases
  vividness/emotionality, reduces arousal, increases parasympathetic tone.
- **This is the "visual" output modality** — and the closest existing analogue to
  Exosoma's world-as-feedback, because the user tracks a moving stimulus.
- An open-source ESP32-C6 EMDR bilateral stimulator (mlehaptics) shows this is
  buildable cheaply.

### Magnetic — TMS

- **Not yet a viable consumer category.** Home repetitive TMS is largely still
  clinical/lab, expensive, and safety-regulated. Treat as the furthest-out modality;
  do not design around it yet.

---

## 3. The strategic read for Exosoma

1. **This is the missing REGULATE side, and it's a partnership layer, not a build.**
   Exosoma shouldn't become another device maker — it should be the **brain** that
   chooses the output.

2. **The device makers all do ONE modality, and none closes the loop.** Pulsetto
   (electrical neck), Nuropod (electrical ear), Apollo (vibration), EMDR (visual/
   tactile) — single output channel, most with thin software. None senses → decides →
   regulates with the right modality. That closed-loop intelligence is Exosoma's model.

3. **The strongest synergy is a partnership, not competition.** Instead of building
   hardware, Exosoma integrates the devices as the REGULATE outputs behind its
   personal model:
   - Low arousal / dysregulated → drive a **Pulsetto or Nuropod** electrical tVNS
     session (the strongest evidence-based calm).
   - Sleep/settle → **Apollo** vibration (the most-tolerated passive mode).
   - Trauma processing / EMDR-style → **bilateral visual/tactile** stimulation woven
     into the narrative world.

   **The "outside the box" version:** Exosoma's narrative game becomes the interface,
   and the device is the hidden actuator. The user thinks they're moving through a
   story; their nervous system is being actively regulated by the right modality for
   their current state. That's the diegetic thesis applied to the OUTPUT side — the
   world isn't just reflecting state, it's *regulating* it.

4. **The WIRED-vs-Wareable split on Pulsetto is the opening.** Reviewers agree the
   hardware is fine but the software/programs are shallow and samey — precisely
   Exosoma's strength (state-driven, personalized, engaging software). Device makers
   have the output hardware but no intelligent software; Exosoma has the model but no
   output device. Complementary.

---

## 4. The honest caveats

- **Electrical tVNS + trauma** — same safety concern as group entrainment.
  Stimulating a dysregulated trauma survivor's vagus nerve needs a clinician's
  judgment, not an autonomous algorithm. The B2B facilitator-in-the-loop model
  protects this; the consumer version must be conservative.
- **The regulatory line.** tVNS is approaching medical-device territory (tVNS is
  Class IIa; Nuropod has FDA Non-Significant-Risk). Integrating these sharpens the
  wellness-vs-medical decision considerably.
- **TMS isn't consumer-ready.** Don't design around it yet.
- **Device integration is fragile.** Different protocols/APIs per device; the
  integration layer is real engineering.

---

## 5. The bottom line

The REGULATE side is a fragmented single-modality landscape — electrical (Pulsetto /
Nuropod / tVNS), vibrotactile (Apollo), visual/tactile bilateral (EMDR devices),
magnetic (TMS, not yet consumer). No player senses → decides → regulates with the
right modality. That closed-loop intelligence is Exosoma's model. The move isn't to
build another device — it's to be the **brain** that chooses the REGULATE output.
In the current architecture the deterministic policy (fed by the personal model)
does the choosing — never an LLM — so the choosing is auditable and
safety-gateable. Integrate these as actuators behind the personal nervous-system
model, with the narrative world as the user-facing interface and the device as the
disclosed regulator (see consent line above). That completes the loop physically
for the first time.
