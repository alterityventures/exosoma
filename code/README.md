# Exosoma — Initial Closed-Loop Codebase

An abstract, device-agnostic skeleton implementing the full SENSE → MODEL → REGULATE
loop, built to the decisions in `../architecture.md`: edge-first data minimisation
(raw biometrics never leave a node), a standard event bus, a small set of state
bands, and conservative policy. It runs end-to-end with a simulated sense source
and proves the loop with a logging output device — no hardware required.

## Run it (closed loop, simulated)

```
cd ~/exosoma/code
python3 -m run_loop [duration_s]
```

It runs a ~95s (or custom) closed loop:
- a simulated wearable emits synthetic SenseFrames (settled → activated →
  dysregulated → settled arc),
- the model classifies them into state bands,
- the policy decides a breath command when dysregulated / activated,
- a logging output records the command.

## Run it with a Polar H10 (single, or DYAD: two straps)

```
# find your straps (addresses pin them apart on macOS)
./.venv/bin/python tools/scan_h10s.py

# single strap
./.venv/bin/python -m run_loop 300 --source h10 --sessions DIR --label "…"

# TWO straps: facilitator + client (the co-regulation dyad rig)
H10_A='<addr-facilitator>' H10_B='<addr-client>' \
  ./.venv/bin/python -m run_loop 300 --source h10-dyad \
  --sessions DIR --label "dyad-001: …"
```

The model keeps one sliding window PER WEARER (a facilitator's calm is
never diluted by a client's arousal); estimates and commands are
attributed to their source; the end-of-run report shows per-source bands
plus a synchrony (band-agreement) line. tools/smoke_dyad.py proves the
plumbing offline with synthetic straps.

## Run it with a real Oura ring (realtime, local-first)

Build `open_oura` (Th0rgal/open_oura, `cargo build --release`), pair your ring to get
a 16-byte key, then use the `OuraSense` adapter in `sense/oura.py`. It re-invokes
`oura live-hr`, parses each beat, computes HRV (RMSSD) from successive IBIs, and emits
SenseFrames with `hr` + `hrv_rmssd` — the metrics the model reads. Oura exposes no
EDA/breath over this path, so the model is now partial-signal tolerant.

Security: the adapter holds your own key and transmits nothing (local computation
only). Never commit the key file. BLE is the attack surface — see
../libraries-and-security.md.

## Structure

```
core/
  types.py       SenseFrame, StateEstimate, RegulateCommand, EventBus, base adapters
  model.py       SlidingModel — per-source windows -> state bands (placeholder thresholds)
  policy.py      SimplePolicy — state band -> RegulateCommand (conservative)
  features.py    NeuroKit2 HRV/EDA/EEG features (thread-safe silencing)
  registry.py    tiny logger
sense/
  simulator.py   SimulatedSense — synthetic biometrics on a thread (swap for real adapters)
  oura.py        OuraSense — realtime adapter for a real Oura ring via open_oura BLE client
  h10.py         H10Sense — Polar H10 chest strap; address-pinnable (two = dyad rig)
  muse.py        MuseSense — Muse 2 EEG/PPG via LSL (pylsl)
regulate/
  outputs.py     LoggingOutput — records RegulateCommands (swap for tVNS/vibration/visual)
  narrator.py    NarrativeOutput — template-first, guardrailed LLM voice (voice only)
  binaural.py    BinauralPacing — binaural-beat .wav writer for auditory entrainment
run_loop.py      wires SENSE -> MODEL -> POLICY -> REGULATE and reports
store/
  session_store.py  SQLite labeled-session recorder (commits per event)
tools/
  scan_h10s.py   find Polar H10 straps + addresses (pin them for the dyad)
  smoke_dyad.py  offline dyad proof with synthetic straps
tests/
  test_contracts.py  9 contract tests pinning the fixed bugs (run them!)
```

## Tests

```
cd ~/exosoma/code
./.venv/bin/python -W ignore tests/test_contracts.py
```

Pins: adapter tag contract (rr_ms), narrative guard (suffixed clinical
terms), store durability (crash-safe commits), bus isolation, policy
clamps, dyad separation (two wearers, zero cross-contamination).

## The abstractions (interface with anything)

- **SenseSource** — any biometric input. Emits `SenseFrame(metrics={name: value})`.
  Write an adapter for Oura / Polar / Empatica / camera in `sense/adapters/`; the
  model only reads the metric *names*, so the same code works with any device.
- **StateModel** — consumes SenseFrames, emits `StateEstimate(band, confidence)`.
- **Policy** — decides the REGULATE modality from the band (this becomes the "brain"
  that chooses tVNS vs vibration vs breath).
- **OutputDevice** — receives `RegulateCommand`, maps it to hardware in `apply()`.
- **EventBus** — decouples producers and consumers; add/remove adapters freely.

## Decisions honored

- **Edge-first / data minimisation**: adapters emit only derived metrics; the model
  runs locally; nothing raw crosses a node boundary.
- **State bands, not branches**: the model outputs a small set of named bands the
  narrative/game writes against, never a judgemental raw number.
- **Conservative policy**: never forces; low intensity; dysregulated → breath pacing.

## Next steps

- Replace the simulator with a real `SenseSource` (Oura/Polar/Empatica/camera).
- Replace `LoggingOutput` with a real tVNS/vibration/visual/bilateral actuator.
- Train/calibrate `SlidingModel` thresholds from validation data.
- Add the mesh (architecture.md) with session consensus and entrainment state.
