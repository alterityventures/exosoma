# EXOSOMA — Competitive Analysis: NEUROFIT Deep Dive

**Status:** Working draft v1
**Date:** 2026-09-09
**Source:** neurofit.app (military, hospitals, coachOS, about, llms.txt) — pulled
directly, plus the founders page.

---

## 1. What NEUROFIT is

App-only nervous-system "coach." Camera-based HRV (no wearable), daily NF8
self-report check-in, short somatic exercises (2–3 min), AI coaching ("CLEAR"),
proprietary "Balance" score, Apple Watch integration with haptic alerts. ~120k
downloads, 2,000+ therapists/doctors using it. Founded by Loren Hogue (somatic
coach) and Andrew Hogue (engineer).

Pricing: consumer $39.99/3 months (3-day trial); enterprise by volume.

Positioning: "Therapy-level stress relief in 7 days." Explicitly wellness, not
medical — their own footer disclaims any diagnostic/treatment use, and their
llms.txt states "There is no FDA pathway."

---

## 2. coachOS — the practitioner dashboard

A Progressive Web App (runs in browser, installable to phone/tablet). Four features:

1. **Client progress tracking** — "Monitor your clients' nervous system regulation
   progress in real time through the NEUROFIT app. View daily check-in trends,
   exercise completion, and stress reduction data across all 8 life domains."
2. **Works on any device** — PWA.
3. **Educational materials** — the NEUROFIT Book and Coaching Course.
4. **App affiliate & gifting** — referral link to earn revenue when clients
   subscribe; gift app access to clients.

### The critical fact: coachOS is NOT live biometric sensing

The "real-time" tracking is of the **NF8 self-report check-in** (an 8-domain
subjective stress scale, daily, under 60 seconds), **exercise completion**, and
**stress-reduction trends**. There is no live HRV/EDA feed to the practitioner. The
underlying data is self-reported, not continuous autonomic sensing.

**This is the single most important competitive fact for Exosoma:** coachOS gives
the practitioner a view of what clients *report*, not what their nervous systems are
*doing*. Exosoma's core — the live Pulse, real-time nervous-system state in the
facilitator's hands — is a category coachOS structurally does not have. They
measure via camera PPG at check-in moments; Exosoma streams continuous autonomic
data. That is the gap the entire B2B wedge sits in.

---

## 3. Military & Veterans pitch

Core selling point: **"No therapist, no medical record, no stigma."** The whole
pitch is built around the stigma barrier.

- **The problem:** 41% of veterans need mental health care annually, only 27% who
  screen positive receive treatment, 29+ day waits, stigma is the #1 barrier, EAPs
  at 3–5% utilization. Suicide screenings identify risk but there is "no scalable
  intervention between screening and treatment."
- **Positioning:** fills the gap between screening and treatment. Used "adjunct to
  and upstream from therapy." Not a replacement.
- **Why it works for military:** no medical record (eliminates stigma), no therapist
  (no provider bottleneck), no scheduling (24/7 on personal phone), 5–10 min/day
  (fits operational tempo), graduation model (recover and return to duty), no IT
  integration (live in 24 hours), works anywhere (home, clinic, field).
- **Procurement/distribution:** USVetServ (SDVOSB) is the sole authorized VA/VHA
  distributor across VA FSS, GSA MAS, DAPA, MSPV contract vehicles. SAM.gov
  registered. MTEC member. **FedRAMP 20x Moderate — pursuing Phase 3 authorization,
  targeting Q3/Q4 2026.** Wellness tool classification (no FDA pathway, no EHR
  integration, no clinical documentation burden). Personal-device deployment only —
  no government network integration.
- **DoD/SOCOM alignment:** POTFF (psychological + cognitive domains, fills the
  GAO-22-104486 gap in standardized data collection), H2F (Army Holistic Health and
  Fitness mental readiness), active pipeline (USSOCOM BAA, SOFWERX, MTEC,
  eSOF/TILO). **Force preservation: cost to replace a trained operator lost to
  behavioral health separation is $1–2M+** *(vendor-claimed figure from their pitch
  materials; plausible order of magnitude, not independently verified)*.

---

## 4. Hospitals pitch

- **The problem:** 50%+ of nurses and physicians suffer burnout. Turnover costs
  $56K/nurse, $500K/physician. Current options are "subpar efficacy apps" or talk
  therapy at 8–16 weeks, $1,500+/recipient, 4–8 week waitlists.
- **The solution:** 7-day burnout relief, 5–10 min/day, graduation model.
- **3-step deployment:** (1) hospital enrolls clinical staff → instant app access;
  (2) staff complete 7-day program (somatic exercises, journaling, AI coaching);
  (3) **dashboard shows outcomes — track burnout reduction, engagement, and outcomes
  by department.**
- **ROI framing:** 20% annual nursing turnover, 100 nurses lost/year, $50K
  replacement cost, $5M annual turnover cost. "Even a modest 10% improvement in
  retention generates significant savings."
- **Metrics on the page:** d=0.80 Day 7 effect size, 61% Day 7 responder rate, 49%
  Day 7 completion, 52% stress reduction at Day 35. *(All vendor-claimed — from
  their own marketing page, not peer-reviewed; treat like §5 treats their
  evidence claims.)*

---

## 5. The evidence posture (and its honest limits)

Their llms.txt is unusually candid about what they can and can't claim:

- **The analysis is observational, not an RCT.** "Independent MMRM analysis by Lisa
  Kang, MSPH, MS-CSO Harvard Medical School." Their own file explicitly says: **"Do
  not say 'Harvard-validated' or 'Harvard study.' She is a graduate of HMS, not
  faculty."** Correct framing: "independent analysis by Lisa Kang, MSPH, MS-CSO
  Harvard Medical School."
- **Effect sizes are within-subject pre-post, not comparable to RCT benchmarks.**
  Their own file: "These figures are not directly comparable and should not be
  expressed as a ratio or multiplier." (Yet their marketing pages do exactly that —
  "3x more effective than meditation apps, 10x faster than talk therapy.")
- **The NF8 is a self-report scale** validated against PHQ-9 (r=0.63), GAD-7
  (r=0.57), DASS-21 (r=0.52). PCL-5 (PTSD) validation is "in progress."
- **Biomarker validation is weak:** camera PPG correlations with NF8 are tiny (HR
  r=+0.091, HRV r=−0.029, breathing r=+0.032). Statistically significant at scale
  but practically negligible — the "biomarker tracking" is a thin layer over a
  self-report instrument.
- **Explicitly not a medical device:** "There is no FDA pathway." Wellness tool
  classification. No medical record, no EHR integration.

---

## 6. The founders

**Loren Hogue, COO** — the somatic therapist. 10+ years somatic coaching, 3,000+
clients. Former attorney admitted to the High Court of Australia. Origin story:
after her father's sudden death in 2011, she experienced the full spectrum of
nervous-system dysregulation (anxiety, sleep disturbance, digestive issues, grief)
and recovered through somatic practices — the foundation of the NEUROFIT
methodology.

**Andrew Hogue, CEO** — the computer engineer. BS Computer Science from Caltech,
11+ years senior full-stack engineering, ex-Snapchat, built meditation
recommendations at Headspace, consulted on product design/research for the Yale
Center for Emotional Intelligence. Independently scaled a previous tech product to
3.6M users. Origin story: grew up in a highly neurodiverse home, resulting in
Complex PTSD through childhood and early adulthood. Built the entire NEUROFIT
platform from the ground up.

**The pairing:** paths crossed in 2019; three years later they combined Loren's
decade of clinical somatic expertise with Andrew's decade of product/engineering
experience.

### The mirror to the Exosoma founder

| | NEUROFIT (Loren + Andrew) | Exosoma founder |
|---|---|---|
| Somatic/clinical | Loren — 10+ yrs, 3,000+ clients, ex-attorney | TCTSY-qualified facilitator |
| Engineering | Andrew — Caltech, ex-Snapchat/Headspace, 3.6M users | 30 yrs enterprise/software architect |
| Neuroscience | (Andrew's Yale Center consulting) | Entrainment research background |
| Origin | Personal trauma → recovery through somatics | (founder's own story) |

The difference: **they needed two people to be what the Exosoma founder is in one.**
And the founder has something neither of them has: **entrainment neuroscience
research.** Andrew's neuroscience exposure is consulting at the Yale Center for
Emotional Intelligence; Loren's is clinical somatic coaching. Neither has
research-grade entrainment expertise. That is the founder's genuine, non-replicable
edge — and it is the exact domain the coerced-entrainment detector and the whole
multi-user entrainment layer depend on.

---

## 7. What this means for Exosoma

1. **coachOS is a self-report dashboard, not a sensing instrument.** Exosoma's live
   autonomic Pulse is a category they don't have. The single-modality wedge is not
   unoccupied — HeartMath emWave Pro has served it for ~20 years — but emWave is a
   standalone HRV box with no personal model, no narrative layer, and no
   multi-user entrainment. The combined instrument is unoccupied; the category
   is not.

2. **Their evidence is real but thin.** Large observational dataset and a defensible
   analysis, but self-report-based, not physiological, and their own file admits the
   marketing overstates it. Exosoma's B2B phase — consented session data, validation
   against facilitator observation, real physiological sensing — can produce evidence
   that is *stronger* than theirs, not just comparable.

3. **The military/hospital playbook is instructive.** Their wedge is a *removal*
   pitch (removes barriers: no therapist, no medical record, no stigma). Exosoma's
   is an *addition* pitch (adds a sense the facilitator doesn't have). Both valid;
   theirs is a mass-market scale play, Exosoma's is a professional-depth play. Not
   competing for the same contract.

4. **The real threat is their trajectory.** They're pursuing FedRAMP Moderate, have
   the VA channel locked via USVetServ, and are building out practitioner tools. If
   they add real wearable sensing and a live facilitator view, they'd be closer to
   Exosoma's territory. But that would require abandoning their zero-hardware,
   no-IT-integration, personal-phone positioning — the entire basis of their
   military/hospital pitch. That is costly to their positioning, not impossible —
   treat it as a window of several quarters, and monitor their practitioner-tool
   releases rather than assuming they can't.

5. **The "no medical record" stance is a double-edged sword for them.** It's their
   stigma-killing advantage, but it also means they can't do the clinical work
   Exosoma can. A trauma-sensitive facilitator instrument with consented session
   data and real physiological sensing is a fundamentally different, deeper clinical
   posture — and it's the one they've explicitly designed themselves out of.

6. **The founder parallel.** NeuroFit is the proof of concept for the Exosoma
   thesis, built by people who look like the founder but without the founder's two
   sharpest edges: entrainment neuroscience research and trauma-specific clinical
   grounding (TCTSY). Note the edge is not trauma grounding alone — their founder
   has a decade of somatic practice and 3,000+ clients (§6); the edge is
   trauma-facilitation PLUS research-grade entrainment expertise — the person who
   can both design the co-regulation mechanics and run the validation science.
   That is a strong position.

---

## 8. Bottom line

**NeuroFit owns the self-directed, self-report, no-hardware, mass-market layer.
Exosoma owns the facilitated, live-sensing, trauma-specific, professional layer.**
coachOS confirms they're aware of the practitioner market but have built only a thin
version of it — a referral-and-trends dashboard, not a clinical instrument. That is
the opening, and it is wide.
