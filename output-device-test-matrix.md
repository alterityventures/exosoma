# EXOSOMA — Output Device Test Matrix

**Status:** v1 survey, 2026-09-17
**Purpose:** every candidate output device for testing the REGULATE side,
mapped by channel × integration path × safety lane × cost, with a
recommended buy order that honors "buy when a workflow hits the wall."
**Companions:** output-modality-map.md (mechanisms + safety + the n=1/n≥2
rule), narrative-voice.md §4 (container), review-2026-09-15.md (build state).
**Price discipline:** US$ unless marked A$/£/€; AUD typically +40–60% landed.
Vendor-claimed figures flagged. Availability checked 2026-09-17 (RayNeo Air 2s
confirmed scarce — the tier alternatives below replace it).

---

## The five channels at a glance

| Channel | Built today (free) | Next hardware | The wall that justifies it |
|---|---|---|---|
| Video/visual | phone/laptop screen: pacer, band colors, 0.5–1 Hz bilateral dot | tethered display glasses ~$299 | private display for separation phase; facilitator HUD |
| Audio | phone speaker, headphones, WebAudio beat-pairs, narrator | **Shokz OpenRun Air 2** (~US$170/A$220) | ears-open sessions; room-audible world |
| Haptic | phone single motor (`Haptic.tap`) | 2× ESP32+DRV2605L+LRA ~A$30 | TRUE L/R bilateral without photic risk |
| Kinaesthetic | MOVEMENT modality (unwired — narrator templates, free) | weighted blanket A$50–150; Sensate ~£300 | passive deep pressure; sternum infrasonic |
| Electrical (tVNS) | none possible on consumer gear | Pulsetto ~$259 manual adjunct | n=1 correlation science only |

---

## 1. Video / visual

**The testbed renders everything already** (pacer, state-band color
fields, bilateral dot at EMDR-safe 0.5–1 Hz). The photic rule from the
modality map stands: anything fast/flickery is screened + facilitator-lane
only; consumer/self-directed stays slow.

### Tethered display glasses ("wearable monitor" class — our lane)

All are USB-C DisplayPort alt-mode mirrors: zero SDK, zero new code, the
phone or Mac drives them like a monitor. This is the SEPARATION-phase
device (birdbath = semi-sealed, immersive but room-remains) and the
private-session display.

| Device | Price | Pros | Cons | Status |
|---|---|---|---|---|
| **VITURE Pro 2** | $299 | 1600 nits (brightest at tier), per-eye 0 to −5D diopter dials (no Rx inserts), sharpest image per the only 3-way head-to-head (Gizmodo 4/5 vs RayNeo Air 4 Pro + XREAL a01+), good speakers | no HDR10 (rivals have it; irrelevant for pacer/band rendering) | **RECOMMENDED** |
| RayNeo Air 4 Pro | $299 | HDR10, 1200 nits | scarce sibling; loses the head-to-head | available |
| RayNeo Air 3s | $199 | cheapest entry | dimmer, older panel | budget fallback |
| Rokid Max 2 | ~$399 (au.rokid.com) | AU store exists, FHD/eye, 50° FOV, 215" | heavier, gaming-skewed | available AU |
| XREAL One Pro | A$1,099 (au.shop.xreal.com) | X1 chip, 3-DOF, electrochromic dim modes, 120 Hz | flagship money for a mirror use-case | AU store |
| RayNeo Air 2s | ~$150–220 | the original pick | **SCARCE** (checked 2026-09-17) | skip |

**Why brightness matters here:** sessions happen in lit rooms, not dark
theatres; a dim panel fights the "room remains" property. Diopter dials
matter if founder is myopic — no inserts to buy/lose.

### Facilitator channel (the dyad-asymmetry device)

| Device | Price | Note |
|---|---|---|
| **Brilliant Labs Frame** | ~$350 | open-source (MicroPython, WebSocket), monocular color micro-OLED, fully documented. Glanceable state in peripheral vision; eyes stay on the client. The HUD-that-is-not-a-dashboard. |
| Even Realities G1 | ~$600 | polished closed alternative |
| Narbis Edge | TBC | feedback-tinting lenses, screen-free NF; interesting but app-locked |

### Parked
- **Quest 3** (~A$700–900): the real blended-world layer device — wrong
  tool for the phone-testbed phase; revisit with the AR/VR/HUD design
  question (narrative-voice.md §8.4).
- **Ultraleap mid-air ultrasound** (contact-us, historically ~$2.5k+):
  "the world touches you with no device" — hands-only targeting;
  curiosity drawer, noted in the modality map.

---

## 2. Audio

**Built:** phone speaker + headphones, WebAudio binaural (legacy) +
**beat-pairs** (near-unison carriers, fade in/out, glide — 2026-09-17),
narrator (template-first, guardrail'd).

| Device | Price | Lane | Note |
|---|---|---|---|
| **Bone conduction (Shokz class)** | ~A$200 | ears-open sessions | room audible, world speaks — the container-fit audio; honest caveat: stereo separation is weak → true binaural beats degrade; use the AM/speaker path for beat work |
| Room speaker (any BT speaker) | $0 | dyad | both wearers in one sound field = literal shared-ritual acoustics; the communitas hardware is a speaker in the corner |
| Wired earbuds per wearer | $0 | dyad individual channels | per-wearer narration/bands without bleed |

---

## 3. Haptic

| Device | Price | Integration | Note |
|---|---|---|---|
| Phone motor (BUILT) | $0 | testbed `Haptic.tap` | single point; no bilateral |
| **2× ESP32 + DRV2605L + LRA** | ~A$30 total | BLE → relay → frame contract | **TRUE L/R bilateral, zero photic risk** — the tactile-BLS variant the modality map wants; DRV2605L = auto-resonance tracking, TI effect library; the parked puck now has a job |
| bHaptics TactSuit | ~$300–400 | bHaptics SDK (per-motor arrays; front 0–15 / back 16–31) | 32-motor expressive vest; **VERIFY Mac SDK path (bHaptics Player on macOS) before buying** — the one unverified link in this table |
| bHaptics Tactosy (palm/sole pads) | ~$125 | same SDK | smaller taste of the same |
| Ultraleap | ~$2.5k+ | proprietary | curiosity drawer (see §1) |

**Design note:** bilateral-tactile via two wrist/ankle points is the
safe EMDR-adjacent path (bypasses photic risk entirely) — for the
facilitator-gated trauma-processing lane AND the self-directed calm lane.

---

## 4. Kinaesthetic

| Device | Price | Lane | Note |
|---|---|---|---|
| **MOVEMENT modality wiring** | $0 | all | the unwired modality that's most TCTSY-on-thesis; narrator templates (invitational movement cues) through the existing guardrail'd pipeline — cheapest real modality to add |
| Weighted blanket | A$50–150 | passive deep pressure | modest but real evidence; the zero-tech kinaesthetic anchor |
| **Sensate** | ~£300 | n=1 | chest puck, sub-audible sternum vibration — **the closest consumer implementation of the infrasound thread**; app-locked like everything consumer; worth one for n=1 if the beat-pairs/infrasound exploration survives testing |
| Vestibular rocking (chair/hammock + pacer metronome) | $0 | all | entrainment through the vestibular channel; zero hardware |
| Whole-body-vibration platform | ~$200+ | park | 25–30 Hz relaxation literature exists; form factor wrong for sessions |

---

## 5. Electrical (tVNS) — the API wall

**Every consumer device is app-locked; no public API on any of them.**
Architectural consequence: **closed-loop ELECTRICAL_TVNS is impossible on
consumer gear.** The honest n=1 pattern is the *manual open-loop adjunct*:
run the device's own program at session start, the rig measures everything,
device timing logged as a session marker — correlation science without
integration. Container-consistent: a human triggers the device; the loop
never drives electricity.

| Device | Price | Site | Note |
|---|---|---|---|
| **Pulsetto** | $259–296 | neck, bilateral, hands-free | cheapest meaningful tVNS; CE/FCC wellness; ~4-min sessions; optional $9.99/mo content (free tier runs programs) |
| Hoolest VeRelief Prime | $199 | neck, handheld | cheapest true electrical; gel tip |
| Truvaga / Truvaga Plus | $325–499 | neck, handheld | gammaCore lineage (FDA-cleared tech, wellness-trimmed) |
| **Nurosym (EU) / Nuropod (US)** | €700 / $900 | ear tragus, wired | **the only device named in sham-controlled trial methods** — strongest research record; CE-certified medical in EU; 30–60 min daily; **TGA personal-import rules need checking for AU** |
| Vagal Buddy | $349 | ear | current-controlled (dose consistency claim — vendor) |

**Closed-loop electrical, if ever:** research-grade programmable
stimulators — **Soterix-class tVNS/tES with protocol control** (~US$2k+).
Same purchase unlocks the TACS lane properly (the modality map's L3).
That's the honest boundary between the $300 consumer adjunct and the
real instrument. Under the n=1/n≥2 rule: facilitator-gated,
mechanism-level consent, detector-as-prerequisite — always.

---

## 5A. PARKED — embedded firmware programming (founder flag, 2026-09-17)

"We need to talk about embedded firmware programming at some point, park
it but remind me." Parked with an explicit trigger list — unpark when any
of these becomes the active task, not before:

1. **The ESP32 puck build** (the soldering-iron day, item 4 in the buy
   order) — DRV2605L haptic driver control, BLE central to the relay,
   the frame contract on embedded. The Mobula8's X12 AIO is the same
   ESP32 family — the fun drone and the therapeutic pucks share a stack.
2. **Sensor-sovereignty payloads** (NIR/thermal on an open airframe) —
   the ArduPilot/ELRS world if the drone lane grows beyond fun.
3. **Any move of the world's deterministic session clock onto hardware**
   (a dedicated pulse device rather than phone/Mac timing).

Reminder mechanism: this note lives in the buy-order trigger for item 4,
so ordering the puck parts IS the unpark event.

## 6. Buy order (walls, not wants)

1. **$0 now:** MOVEMENT wiring + phone haptics → five modalities testable
   on owned hardware (breath, narrative, binaural/beat-pairs, haptic,
   movement)
2. **Bone conduction ~A$200** — immediate, container-fit
   **[ORDERED 2026-09-17: Shokz OpenRun Air 2, A$229, Amazon AU]**
3. **VITURE Pro 2 $299** (or Air 3s $199) — separation-phase display,
   zero integration (replaces the scarce Air 2s)
4. **2× ESP32 pucks ~A$30** — true bilateral; the soldering-iron day
5. **Pulsetto ~$259** — if tVNS n=1 adjunct science is wanted
6. **Brilliant Labs Frame ~$350** — when real dyad sessions start
   (facilitator channel)
7. **bHaptics TactSuit** — when bilateral-tactile beyond 2 points is
   scheduled (verify Mac SDK first)
8. **Soterix-class ~US$2k+** — only when a closed-loop electrical
   experiment is designed, reviewed, facilitator-gated

Tiers 3–8 all inherit the n≥2 rules (output-modality-map.md addendum):
mechanism-level consent, open-loop defaults, holder authority, detector
prerequisite — the consumer surface stays open-loop forever.

---

## 7. The claims rule (2026-09-17, founder-stated)

**Exosoma claims no efficacy for anything — trauma treatment included.**
What has evidence is the MODALITIES, and that evidence belongs to their
own literatures, not to us:

- TCTSY: RCT support — which is why it is Medicaid-reimbursable and
  VA-used. (Founder is a qualified TCTSY facilitator; the movement-cue
  lane speaks that protocol's language, and cites its evidence where
  relevant — as THEIR result, not ours.)
- HRV biofeedback / paced breathing: decades of RCT literature.
- tVNS, EMDR/BLS, neurofeedback: each carries its own evidence grade,
  honestly flagged in the modality map.

**Modality-agnostic by design** is the enforcement of this rule: the
instrument can deliver and measure any of them; it endorses none of
them. "Exosoma treats trauma" = medical-device claim with an evidence
burden we cannot carry (and should not want at n=1). "Exosoma delivers
TCTSY-informed movement cues and measures the physiological response"
= instrument-maker claim, true on its face, carrying zero efficacy
assertion. The evidence stays where it lives: in the modality's
literature, cited, current, and never restated as ours.

This rule binds all public text (précis, skeptic page, practitioner
page) and all internal docs; it is the companion to the clinical-posture
"deliberately undecided" line (exosoma-design.md §11) and the vendor-
claim flagging discipline already applied to NeuroFit et al.

---

*Vendor-claimed figures (Pulsetto session lengths, Vagal Buddy dose
consistency, Sensate's mechanism framing) are flagged as such; nothing
here upgrades an evidence grade. Availability and prices are a snapshot —
verify at checkout; the RayNeo Air 2s scarcity is the cautionary tale.*

---

## 7A. The open-ness criterion (2026-09-17, founder question)

**Purchasing rule: standard-transmission devices over ecosystem devices.**
A device passes if its CORE CHANNEL is an open standard the vendor cannot
close — not merely if it has an app or SDK.

| Device | Core channel | App needed? | SDK? | Verdict |
|---|---|---|---|---|
| VITURE Pro 2 | USB-C DisplayPort Alt Mode (standard) | no — 2D display works app-free on any DP-alt host | YES — official C SDK (USB 0x35CA, Linux/macOS/Win/Android + WASM/WebHID browser SDK; head-tracking + display control) | **PASS — unusually open**; SDK enables head-pose as future input channel |
| Shokz OpenRun Air 2 | Bluetooth A2DP/HFP (standard) | no — pairs like any headphone | no (irrelevant for an audio sink) | **PASS**; caveats: BT-only (no wired fallback — dead battery = dead device mid-session, charge discipline), ~200ms latency (fine for narration) |
| Brilliant Labs Halo | BLE + cloud AI hooks | partially | "coming soon" (unfulfilled) | **PROBATION** |
| tVNS (all consumer) | proprietary app protocols | yes, mandatory | none | **FAIL** (why closed-loop tVNS is impossible) |
| Sensate | app-locked | yes | none | **FAIL** |
| ESP32 pucks (build) | BLE + our protocol | no | we ARE the SDK | **MAXIMALLY OPEN** |
| bHaptics TactSuit | proprietary + SDK | player app | yes (verify macOS path) | **VERIFY BEFORE BUY** |
| Ultraleap | proprietary | yes | yes | curiosity drawer (gates nothing we need) |

**The pattern the test predicts:** the buys that failed it (tVNS, Sensate)
are exactly the ones where meaningful integration is impossible; the buys
that passed (VITURE, Shokz) integrate on day one with zero new code. Apply
the criterion BEFORE checkout on every future output device.

## 8. Purchase links — cheapest vs. quickest (checked 2026-09-17)

| # | Item | Quickest (fastest to door) | Cheapest (patience wins) | Price spread |
|---|---|---|---|---|
| 1 | Bone conduction | **✅ ORDERED 2026-09-17** — Shokz OpenRun Air 2, A$229, Amazon AU (official SHOKZ store, B0H2GW1SD3) — first output-hardware purchase of the test rig | — | A$229 |
| 2 | ESP32+DRV2605L+LRA ×2 | Core Electronics (AU, core-electronics.com.au) or local maker store — parts in stock, days | AliExpress direct (DRV2605L breakout ~$3-5, ESP32-C3 ~$3, LRA ~$2) — 2-4 wks | ~A$30 total either way; time is the trade |
| 3 | Display glasses | AU street is **A$629** (PCMag AU review: A$499 stated, A$629 Best Deal) — the US$299 prices are US-only (CORRECTION: earlier 'Amazon $299 coupon' was Amazon US, does not apply to AU) | **Import direct: shop.viture.com/products/viture-pro-2-xr-glasses US$299 ≈ A$450 + ship ~A$30-50 + 10% GST ≈ ~A$530-550 landed**; or XREAL a01+ A$499 local (PCMag AU prior pick, same display class); Rokid Max 2 au.rokid.com; RayNeo Air 3s $199 if budget rules | A$199–629 (AU-real) |
| 4 | tVNS adjunct | Pulsetto direct — pulsetto.tech (ship AU; BOGO-50% and 2-for-1 offers appear) | Watch for the multi-buy promos; Hoolest VeRelief Prime $199 is the floor if handheld OK | $199–296 |
| 5 | Facilitator HUD | **Brilliant Labs Frame is DISCONTINUED** (product page 404s, verified 2026-07-29) — successor **Halo $399** at brilliant.xyz — BUT open-source claim unfulfilled so far (firmware/design "coming soon") | A used Frame via eBay (~$250?) is the open-source path that still works; docs.brilliant.xyz stays up | $250–399 |
| 6 | Haptic vest | bHaptics direct — bhaptics.com (US ship; verify Mac SDK first) | Steam sale / Amazon warehouse for TactSuit | ~$300–400 |

**Notes from the link-check:**
- VITURE Pro 2 launched Aug 2026 at $300 (roadtovr.com); the Amazon
  $299-coupon deal (checked Sep 16) makes Amazon the pick — quicker AND
  cheaper than the official store.
- Brilliant Labs correction: Frame is gone; Halo is the current model
  but its open-source repo is "coming soon" — the open-source facilitator
  HUD assumption in §1 needs this caveat until the repo lands. A used
  Frame (MIT-licensed, documented at docs.brilliant.xyz) may be the more
  honest developer path today.
- ESP32 parts: the soldering-iron day is 2-4 weeks away if ordered from
  AliExpress, ~2 days if Core Electronics has the DRV2605L breakout —
  the puck build is the one place where quick-and-local beats cheap.
- Pulsetto multi-buy offers make a dyad pair (two devices, one holder +
  one client) cheaper per unit — but check the n≥2 rules before buying
  for a second person: tVNS on a non-founder is facilitator-lane
  research, not a product behavior.

**Accessibility note (2026-09-17):** bone conduction helps conductive
hearing loss (bypasses outer/middle ear — BAHA mechanism; even consumer
BC devices improved speech recognition in conductive/mixed loss, PMC
2025) but NOT sensorineural loss (vibration still ends at the damaged
cochlea; profound sensorineural = cochlear-implant territory). Design
consequence: for Deaf/hard-of-hearing participants the HAPTIC channel
inverts to primary — rhythm-on-the-body is how Deaf experience of music
already works, and VIBRO_BREATH/haptic-weather is the instrument's
native "state to rhythm" translation. Don't translate audio to
captions; translate state to body-rhythm. Accessibility lane, not a
near-term build.

**Quickest full path to five channels:** Shokz AU (48h) + Core
Electronics pucks (days) + Amazon VITURE coupon (days) ≈ under a week,
~A$750 landed, for audio-open + bilateral-haptic + private-display —
every channel except tVNS and the vest live on real hardware.
