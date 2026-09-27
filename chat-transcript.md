# Exosoma — Design Conversation Transcript

Full working conversation developing the Exosoma concept: a somatic therapy tool
using entrainment, biofeedback, and a narrative/game/ARG layer, staged by hardware
involvement, with a B2B facilitator-instrument-first go-to-market.

Date: 2026-09-09
Status: working notes / design ideation

---

## 1. The name and initial framing

"Exosoma" — exo (outside) + soma (body). The strongest reading: an external body
that senses your internal body and helps regulate it. Not a chatbot with a pulse
sensor bolted on, but a system whose entire reason to exist is nervous-system
regulation.

## 2. The core thesis (initial)

Most biofeedback products are reactive dashboards: they show HRV, you look at it,
you try to breathe. The loop is broken — data goes one way, the human does all the
interpretation and regulation alone.

Exosoma's thesis: the external body closes the loop. It doesn't just measure your
nervous system — it regulates it, in real time, through the channels your nervous
system already uses: breath, movement, sound, touch, and (later) direct neural
signals. The wearable is the sense organ; the model is the nervous system; the
yoga/AR/haptics are the motor output. One continuous sensorimotor loop.

### The loop

```
SENSE → MODEL → REGULATE → SENSE...
```

1. **Sense** — wearables stream continuous autonomic data: HRV, HR, respiration,
   skin conductance (EDA), temperature, movement. The signal of interest is state,
   not numbers: sympathetic vs. parasympathetic dominance, arousal, dysregulation
   events.
2. **Model** — a local model learns your baseline and your patterns. Not population
   norms — your nervous system's idiosyncratic signatures. This is the moat: a
   personal nervous-system model nobody else can have.
3. **Regulate** — the model doesn't just report; it intervenes through the right
   channel for the current state: breath (paced breathing cues), movement
   (trauma-sensitive yoga in AR), sound/touch (later: haptics, kinesthetics,
   binaural/tonal cues).
4. **Learn** — every intervention's effect feeds back into the model.

### Why the local model is the right call (and the moat)

- Autonomic data is the most intimate data a person has. It cannot leave the
  device. Local-first is the only defensible posture.
- The model's value is personal, not general. A nervous-system model trained on
  population data is a mediocre regulator for any one person. Yours is trained on
  you. Switching costs are enormous.
- Latency. Regulation is real-time. A dysregulation event needs a response in
  seconds, not a round-trip to a server.

### The trauma-sensitive yoga piece — the differentiator and the danger

Trauma-sensitive yoga (TSY) is a specific, evidence-based practice built on
invitational language and choice — the practitioner is never told what to do, only
offered options, because trauma survivors need agency over their own bodies. That
principle must be baked into the product:

- Invitational, never imperative. The system suggests, never commands.
- Choice and control are the therapy. The user must always be able to decline,
  modify, or stop. A "no" is data, not failure.
- The model must learn avoidance vs. regulation. A user who consistently declines a
  certain movement isn't being difficult — that's signal.

Need a clinical collaborator early. TSY is a clinical protocol with a specific
lineage; you can't call your yoga "trauma-sensitive" without grounding it in the
actual method.

### Roadmap (initial)

- **Phase 1** — the closed loop, minimal viable body: one wearable, local model,
  two regulation channels (adaptive paced breathing + trauma-sensitive yoga in AR).
- **Phase 2** — deepen the model: longitudinal personal model, more channels
  (haptics, kinesthetics, sound), AR matures.
- **Phase 3** — advanced biomed: EEG, fMRI (research/validation tool, not consumer),
  haptics/kinesthetics as full regulation channels.

### The hard problems

1. Safety — intervening in someone's nervous system. Need a hard fail-safe, clear
   contraindications, clinical review. Wellness vs. medical device decision early.
2. The trauma piece is clinical — need a TSY-trained collaborator and trauma-informed
   design review.
3. Measurement validity — consumer wearables' HRV/EDA accuracy varies wildly.
   Validate against a reference device.
4. The "no" problem — building a model that respects refusal while still learning.

### What to do first

Not build. Validate the loop with a paper prototype: one person, one wearable, one
week, a human acting as the "model." Does the loop actually regulate?

## 3. Multi-user: entrainment

Entrainment is the natural extension. When people share rhythmic activity, their
autonomic systems literally synchronize — heart rates, respiration, even brain
waves converge. It's the mechanism of co-regulation: one person's calm nervous
system can regulate another's. A dysregulated nervous system often can't regulate
itself, but it CAN be pulled toward regulation by a synchronized group.

### The core design insight: the game is a Trojan horse

Nobody will do "group biofeedback therapy." It's awkward, clinical, and the
explicit framing makes people self-conscious — which raises arousal, which defeats
the purpose. But people will absolutely play a cooperative game where they have to
breathe together to solve a puzzle. The game gives cover. The regulation happens as
a byproduct of play. The game mechanics ARE the regulation; the regulation is never
the stated goal.

### Entrained vs. divergent play

- **Entrained mode (cooperative)** — players' biometrics are the game input. A
  puzzle only unlocks when the group's heart rates converge. This is the
  social-engagement state (ventral vagal): connection, safety, presence.
- **Divergent mode (the wildcard)** — one player deliberately breaks sync, and that
  divergence gives them a different capability. This is the mobilization state
  (sympathetic): alert, activated, ready.

The game teaches nervous-system literacy through play. And it resolves the
trauma-safety tension: divergence is not failure — it's a legitimate, valued role.
The game never punishes a "no."

### The ARG layer

The game shouldn't stay in the headset. The narrative says "the signal is hidden in
the city" — the real activity is a synchronized walk, with the group's biometrics
driving the game's world state. The ARG's mystery is the hook that gets people to
show up and synchronize. The mystery is the reason to entrain; the entrainment is
the real product. The ARG is also the acquisition engine.

### The tension

Entrainment is powerful and therefore dangerous. A synchronized group can pull an
individual into a state they didn't choose — that's groupthink, and for a trauma
survivor it can be re-traumatizing. The resolution: entrainment is offered, never
imposed. Every player always has an exit, and the exit is a legitimate game role.
The system must detect when a player is being swept into entrainment against their
will (biometrics converging but behavioral signals resisting) and gently offer them
the wildcard role. Detecting coerced vs. willing entrainment is the best research
contribution.

### Architecture implication: local entrainment

Entrainment needs shared timing, which suggests cloud sync — but that breaks the
local-first moat. Resolution: same-room local entrainment. Devices on a local
network, synchronizing directly, no cloud. Real presence, real bodies, real
co-regulation. Distributed cloud entrainment later, and only with explicit opt-in.

## 4. "Like Ingress for trauma therapy" — then dropped

The Ingress mapping was considered (portals, walking, persistent world, factions,
ARG) and then explicitly dropped as a touchpoint. The constructed-world version is
stronger than a real-map version: you control the metaphor completely, and the
world can be shaped to mirror the user's internal state rather than the other way
around.

## 5. The world-building / narrative / storytelling framework

### The world's core metaphor

Inside vs. outside, self vs. other, the body you inhabit vs. the body that
surrounds you.

The premise: there is a place called the **Exosoma** — a vast, living structure that
is the "external body" of a civilization. It senses, remembers, and regulates itself
the way a nervous system does. But it has been **fractured** — its parts have
stopped communicating, its rhythms have desynchronized, and it is slowly
dysregulating. The player's job is not to fight anything. It is to reconnect the
Exosoma's parts — to help a broken nervous system find its rhythm again.

The player is a **Soma** — a being who carries a fragment of the Exosoma's lost
rhythm inside them. Every player is literally a piece of the world's nervous system.
That's why your regulation matters: when you regulate, the world regulates. The
game's fiction and the game's mechanic are the same thing.

The key move: the player isn't a hero fighting a villain. The player IS the world,
healing itself. There is no enemy, because the enemy is dysregulation itself — and
you can't defeat dysregulation by fighting it. You can only regulate it.

### The two forces

**The Chorus** — the entrainment force. The Exosoma's connective tissue: the rhythms
that bind its parts together, the shared breath, the synchronized pulse. Aesthetic:
resonance, convergence, warmth, the color of a steady heartbeat. Practice:
entrainment, group, breath, presence. The social-engagement state — connection,
safety, belonging.

**The Spark** — the divergence force. The Exosoma's activation: the sharp signal
that says "here, now, act." The lone voice that breaks the pattern. Aesthetic:
ignition, clarity, the color of a spike of attention. Practice: deliberate
activation, the solo sprint, the wildcard. The mobilization state — agency, alertness,
the capacity to act.

The Exosoma is not healed by one force winning. It is healed by both forces in
dynamic balance. Dysregulation, in the fiction, is exactly what happens when one
force dominates: a Chorus that never stops synchronizing is a world that can't
respond to danger; a Spark that never rests is a world that burns out. The player's
journey is learning to move between them — which is, precisely, nervous-system
regulation.

### The narrative structure: three layers

- **Layer 1 — The personal thread (solo).** Each player has a **Fragment** — a piece
  of the Exosoma's lost rhythm that only they carry. As the player regulates, the
  Fragment "wakes" — it reveals memories of the Exosoma's past, fragments of its
  lost song, pieces of the larger mystery. The solo practice is framed as attuning
  to your Fragment. The personal model is the Fragment's memory.
- **Layer 2 — The shared thread (cooperative).** The Exosoma's parts can only
  reconnect when Fragments resonate together. This is the entrainment layer: two or
  more players bring their Fragments into resonance, and the world responds. The
  fiction gives the co-regulation a reason: you're not just breathing together,
  you're reconnecting the world's nervous system.
- **Layer 3 — The mystery (ARG).** Beneath both threads runs a deeper question: what
  fractured the Exosoma? The answer is never stated — it's discovered. The reveal
  is the thesis: the Exosoma was never broken by an enemy. It was broken by
  disconnection. And it heals the same way it broke — through connection.

### The trauma-safe design, baked into the fiction

- No failure states. You can't lose, because there's no enemy and no competition.
- The "no" is a legitimate move. A player who can't entrain isn't failing the
  Chorus — they're being a Spark.
- Invitational language is the world's voice. The Exosoma never commands. It offers.
- The world is a mirror, not a judge. It reflects your state back without evaluating
  it. The world never blames you for what it feels.

### The world-building framework (summary)

- **The Exosoma** — a living structure that is a civilization's external nervous
  system, fractured and dysregulated.
- **The Soma** — the player, a being who carries a Fragment of the Exosoma's lost
  rhythm.
- **The Chorus** — the entrainment force: connection, resonance, the
  social-engagement state.
- **The Spark** — the divergence force: activation, agency, the mobilization state.
- **The Fragment** — the player's personal thread: their solo practice, their
  personal model, their piece of the mystery.
- **The Fracture** — the central mystery: what broke the Exosoma, discovered through
  play, never stated.
- **The Resonance** — the cooperative mechanic: Fragments entraining, the world
  reconnecting.
- **The Leak** — the ARG layer: the Exosoma bleeding into reality, the reason to
  show up.

The throughline: the world is a nervous system, the player is a piece of it, and
healing the world is regulating yourself.

## 6. Back to a somatic therapy tool (TCTSY-grounded)

Reframed as a somatic therapy tool like TCTSY, using entrainment and biofeedback,
staged by hardware involvement. The user is a qualified TCTSY facilitator.

### The invariant core (the floor, and the spine)

TCTSY's load-bearing principles are not optional, and they must survive every
hardware layer:

- Invitational language — the system offers, never commands.
- Choice — the participant always chooses; declining is a legitimate, valued move.
- No touch — TCTSY forbids physical adjustment.
- Interoception — feeling the body from the inside, not achieving a pose or number.
- Present-moment, not performance.

### The staged layers

- **Layer 0 — The Practice (no hardware).** Pure TCTSY: breathwork, movement,
  choice, interoception. The accessibility floor. The product must never require a
  higher layer.
- **Layer 1 — The Mirror (basic wearable).** HRV, HR, respiration, EDA. Adds
  exteroception of the internal — a bridge for interoceptive deficit. The practice
  adapts to live state. The personal model begins here.
- **Layer 2 — The Chorus (entrainment).** Same wearables + local network. Multi-user,
  same-room. Co-regulation. Entrainment is offered, never imposed.
- **Layer 3 — The Deep Body (advanced biomed).** EEG, haptics, kinesthetics, AR.
  Haptics as a safe, non-invasive proxy for touch (respecting the no-touch
  principle). EEG for brain-state. AR for spatial guidance.
- **Layer 4 — The Lab (fMRI).** Research and validation only. Validates the model's
  state classifications against ground truth, then folds findings back into the
  wearable-only inference.

### The design tension

Biofeedback can become a performance metric — "your HRV is low, do better" — which
is anti-therapeutic for trauma. The resolution: feedback is information, never
evaluation. The system never says "your HRV is bad." It says "I notice your heart is
racing — would you like to try a grounding breath?" The data is a mirror, not a
score.

## 7. The facilitator reframe

The user is a qualified TCTSY facilitator. The spine is the facilitator, not the
protocol. TCTSY is one modality; there are others (somatic experiencing, sensorimotor
psychotherapy, polyvagal-informed work, Hakomi, trauma-informed yoga in other
lineages, breathwork traditions). The platform is built on the shared core all
trauma-sensitive somatic work holds in common, and lets the facilitator bring
whichever modality fits the moment.

### The shared core

- Invitational, never imperative.
- Choice and agency.
- Interoception.
- Pendulation / titration (SE's core; TCTSY's pacing).
- Grounding and resourcing.
- The body as the site of the work.
- Trauma-informed safety.

### The facilitator is in the loop

The platform is not autonomous. It's a co-pilot for a human facilitator. The model
doesn't decide the intervention; it informs the facilitator's decision. The
facilitator reads the client's live state and chooses the modality, pacing, and
invitation using trained judgment. This is also the safety architecture: a human
with clinical judgment is always in the loop.

### The two products hiding in here

1. **A facilitator's instrument** — a professional tool for qualified practitioners.
   B2B-ish, higher trust, higher price, smaller market. The facilitator is in the
   loop. The natural fit for the user's background and the safest place to start.
2. **A self-guided consumer tool** — the same sensing and practice, but autonomous.
   Bigger market, but requires the model to make therapeutic decisions alone — a
   much harder safety problem.

Start with the facilitator's instrument. The consumer product can grow out of it
later.

## 8. B2B-first go-to-market

B2B-first is more than a business decision — it's a credibility flywheel that the
B2C product cannot exist without.

### Why B2B-first is strategically correct

- Credibility is earned at the practitioner level, not the consumer level. A
  practitioner can judge whether your biofeedback is valid; a consumer can't.
- Practitioners are the distribution channel to consumers. Every facilitator who
  uses your instrument is a living endorsement.
- Practitioners generate the data and the research you need.

### The flywheel

```
Sell to practitioners → they use it in real sessions
        → they give you clinical feedback + session data (consented)
        → you run studies, publish, build credibility
        → credibility sells more practitioners (and later, consumers)
        → more usage → more data → better model → better product
```

### The wedge: what makes practitioners buy

Practitioners won't buy a "biofeedback platform." They'll buy a tool that makes them
better at their job. The pitch: you already have trained judgment; this gives you a
sense you don't naturally have.

Wedge features:
- **Live session view** — the facilitator sees the client's nervous-system state in
  real time and uses it to pace, pendulate, and choose invitations.
- **Session recording and notes** — captures the session (with consent) for review.
- **Modality-agnostic** — works with TCTSY, SE, sensorimotor, polyvagal-informed
  work, whatever the practitioner uses.
- **Privacy-preserving local-first** — autonomic data stays on device.

### The research engine (the real moat)

- Consented session data with real clinical context.
- Validation studies — does the wearable's "dysregulation" signal match what the
  facilitator observes?
- Efficacy studies — does live biofeedback-informed pacing regulate clients faster
  or more durably?
- The coerced-entrainment detector — genuinely novel research.

### The sequencing to B2C

1. B2B instrument — facilitator in the loop.
2. Supervised consumer mode — remote human or the client's own practitioner
   reviewing sessions.
3. Self-guided consumer mode — the model makes decisions, but only for lower-acuity
   use, with the practitioner network as referral/oversight.

### The honest risks

- B2B is a slower, smaller market.
- Practitioners are discerning and busy. The instrument has to be less work than not
  using it.
- Need the clinical/regulatory posture early (wellness vs. medical device, IRB).

### What to do first

The wedge, proven in the user's own practice — then one pilot practitioner.

## 9. Competitive analysis: NEUROFIT

### What NEUROFIT is

App-only nervous-system "coach." Camera-based HRV (no wearable), daily check-ins,
short somatic exercises (2–3 min), AI coaching ("CLEAR"), proprietary "Balance"
score, Apple Watch integration with haptic alerts. Founded by Loren Hogue (somatic
coach, 10+ yrs, 3,000+ clients) and Andrew Hogue (CTO, ex-Snapchat/Headspace).
~120k users, 2,000+ therapists/doctors using it.

Pricing: Monthly $19.99, quarterly $39.99, yearly $124.99–179.99. 3-day trial.

Positioning: "Therapy-level stress relief in 7 days." Claims 54% less stress after
one week, 39% drop in 7 days, "3x more effective than meditation apps, 10x faster
than talk therapy." Explicitly wellness, not medical (their footer disclaims any
diagnostic/treatment use).

Products: Consumer app + verticals (Military/VA, Hospital staff, Teams/Organizations).
Practitioner tools: "coachOS" dashboard, dysregulation quiz, glossary, personalized
somatic exercise tool.

### Where NEUROFIT is strong

- Distribution and credibility engine (2,000+ practitioners, clinical advisory
  board, independent analysis, accelerator acceptance, VA channel).
- Zero-friction entry (no hardware, camera HRV).
- The measure-act-remeasure loop (their core insight, same as ours).
- Founder credibility (Loren is a real somatic practitioner).

### Where NEUROFIT is weak (our openings)

1. Self-directed, not facilitated. No qualified facilitator in the loop. For trauma
   work, an autonomous app making therapeutic decisions is a real limitation.
2. Camera HRV is a compromise — less accurate, less continuous than a wearable.
3. No entrainment, no co-regulation. No group layer at all.
4. No trauma-specific protocol. They're a general stress-relief product and
   explicitly disclaim trauma treatment.
5. The "54% less stress in 7 days" claim is self-reported marketing, not a validated
   clinical outcome.

### The strategic read

NEUROFIT validates the market and the core loop. It also shows the ceiling of the
pure-B2C, no-hardware, no-facilitator approach: a mass-market stress-relief app, not
a trauma instrument.

| | NEUROFIT | Exosoma |
|---|---|---|
| Market | B2C mass-market stress | B2B facilitator instrument → B2C |
| Facilitator | None (self-directed) | Qualified practitioner in the loop |
| Sensing | Camera HRV | Staged: wearable → EEG → haptics |
| Modality | General somatic | Trauma-sensitive, TCTSY-grounded, multi-modality |
| Group | None | Entrainment / co-regulation |
| Evidence | Self-reported marketing stats | Consented session data + validation studies |
| Clinical posture | Wellness (explicitly not medical) | Trauma-informed, clinical-grade |

The honest risk: NEUROFIT has a 3-year head start, 120k users, and a credibility
machine. The wedge is the professional layer they've only gestured at. Win the
practitioners, publish the evidence, and the B2C layer becomes a conversion of an
audience that already trusts the method.

## 10. The narrative/game layer as a category, not a feature

The multi-user layer reframed from a feature (group therapy) into a category (a
game). NEUROFIT is a utility; Exosoma is a world.

NEUROFIT's model is transactional: open app → measure → do a 2-minute exercise → see
your number improve → close app. A utility gets used when you're stressed and
abandoned when you're not. The narrative layer solves the retention problem
structurally: a story unfolding, a mystery, a Fragment growing, a world that
changed. That's the retention engine of every successful game, and it's the thing a
wellness utility structurally cannot have.

### The game layer as the anti-utilitarian wedge

1. It removes the clinical frame. "Group somatic therapy" is a hard sell; a game is
   play. The regulation happens as a byproduct of play, never the stated goal.
2. It solves the "no" problem elegantly. In group therapy, declining is a visible,
   loaded act. In a game, divergence is a role — the Spark, the wildcard.
3. It creates the retention and community that therapy can't. People form
   communities around shared worlds, not "group somatic therapy sessions."

### The narrative layer as a B2B differentiator too

- A practitioner using NEUROFIT's coachOS is using a dashboard. A practitioner using
  Exosoma is leading a world.
- The narrative gives the facilitator a language that's less clinical and more
  accessible. "Your Fragment is resisting the Chorus today" is a gentler way to name
  dysregulation than "your HRV indicates sympathetic dominance."
- For the B2B sale, the game layer is a differentiator practitioners can't get
  anywhere else. Every somatic tool is a dashboard; none is a world.

### The honest tension

- The game must never trivialize the trauma work.
- The facilitator must stay in the loop.
- The "fun" has to be real. A game that's secretly therapy and doesn't work as a
  game will fail at both. Need game designers, not just clinicians and engineers.

### Updated competitive read

| | NEUROFIT | Exosoma |
|---|---|---|
| Category | Wellness utility | Game + therapeutic instrument |
| Engagement | Transactional (measure → act → number) | Narrative (world, mystery, Fragment, return) |
| Multi-user | None | Entrainment as gameplay, not group therapy |
| Trauma framing | Explicitly therapeutic | Playful cover, trauma-sensitive core |
| Retention | Habit loop, numbers | Story, community, mystery |
| Word-of-mouth | "Reduced my stress" | "You have to sync heartbeats to open the door" |
| Facilitator | Dashboard (coachOS) | Guide in a world |

The strategic thesis: NEUROFIT owns the utility layer. Exosoma owns the world
layer. The game is the moat, the narrative is the retention engine, and the
trauma-sensitive core is the thing that keeps it honest.

## 11. Full design (game, narrative, facilitator)

See the separate high-level design document (exosoma-design.md) for the complete
design: the seven entrainment game systems, the three-act ARG structure, the
facilitator-as-Game-Master session interface, the four-layer architecture, the
safety architecture, and the staging map.

## 12. Team, deliverables & budget (6-month PoC)

The worldbuilding needs work but is only half an hour old. The team is the thing
that actually gets to a workable PoC. The user proposed six roles (trauma lead,
biomed lead, narrative lead, architect, engineer, ui/ux lead) and asked what else.

**Founder profile (drives the team shape):** qualified TCTSY facilitator; qualified
enterprise and software architect with 30 years' experience; neuroscience research
background specialising in entrainment. The founder covers the trauma lead, the
architect, and part of the biomed lead (entrainment domain expertise). This removes
the architect hire and lightens the biomed lead.

### The four missing roles

1. **Product lead / producer — the most important gap.** Six disciplines pull in six
   directions. Someone has to hold the 6-month scope, sequence the work, and keep
   the clinical, game, and tech threads from diverging. Without this, the PoC
   becomes six parallel projects that don't integrate. Hire first.
2. **Game designer — distinct from narrative lead.** The narrative lead writes the
   world and story; the game designer makes it *playable* — the actual mechanics of
   the Resonance Gate, the Spark, the Ritual, the difficulty curve, the
   moment-to-moment feel. A game that's secretly therapy and doesn't work as a game
   fails at both.
3. **ML / data scientist — the moat.** The personal nervous-system model is the
   entire defensible advantage. State classification (HRV/EDA/respiration →
   arousal), personal baseline, dysregulation detection. Not the architect's or
   engineer's job — a distinct, hard skill.
4. **Research coordinator — the B2B thesis depends on it.** IRB approval, consent
   design, study protocol, data governance. Without it, no validation study; without
   the validation study, no credibility wedge.

Also worth having part-time/consultant: regulatory/compliance (wellness-vs-medical
decision), legal (consent, liability), and signal processing (fold into biomed lead
+ engineer for the PoC).

### PoC success criteria (what "workable" means)

1. The closed loop works — sense → model → regulate, with a real facilitator and a
   real wearable, actually shifts a nervous system.
2. The game engages — a playable slice: one Resonance Gate, one Spark, one Ritual.
3. The sensing is valid — the wearable's state classification matches facilitator
   observation (the validation study).
4. A small pilot — 2–3 real practitioners use it in real sessions and give feedback.

Out of scope for the PoC: the full world, the ARG, EEG, haptics, B2C. The PoC is
Layer 0–1 (no hardware → one wearable) plus a playable slice of the game.

### The full team

| Role | FTE | Timing |
|---|---|---|
| Product lead / producer | 1.0 | Full 6 months |
| Trauma lead (founder) | 0.4–0.5 | Front-loaded, then iteration |
| Biomed lead | 0.3–0.4 | Front-loaded, then validation |
| Narrative lead | 0.4–0.5 | Front-loaded, then lighter |
| Game designer | 1.0 | Full 6 months |
| ML / data scientist | 1.0 | Full 6 months |
| Architect (founder) | 0.3–0.5 | Front-loaded, then support |
| Engineer | 1.0–2.0 | Full 6 months |
| UI/UX lead | 0.5–1.0 | Full 6 months |
| Research coordinator | 0.3 | Mid, then full for pilot |
| Regulatory + legal (consultants) | 0.1 | Early, then as needed |

~5.5–6.5 hired FTE for 6 months (founder's three roles are not hires).

### Budget (AUD, 6 months)

**Lean** (1 engineer, part-time leads, off-the-shelf wearables): salaries $330–420k,
hardware $20–40k, legal/regulatory/IRB $15–30k, contingency 15% → **~$420–565k**.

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

Full detail in team-budget-deliverables.md.
