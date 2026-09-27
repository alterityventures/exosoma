"""Contract tests for the Exosoma closed loop's cross-module seams.

These pin the bugs found in the 2026-09-15 review so they cannot regress:

  1. Adapter tag contract: H10/Muse/Oura all carry the RR series in frame
     tags under `rr_ms` — the key SlidingModel's NeuroKit2 path reads.
     (The H10 shipped `rri_ms` and silently lost rich HRV.)
  2. Narrative guardrail: suffixed clinical/evaluative terms ("dysregulated",
     "activated", "improved") must be blocked, on-brand templates must pass.
     (The old \b(stem)\b regex passed them.)
  3. SessionStore durability: events are committed as they arrive; a hard
     crash mid-session must not lose already-recorded data.
  4. EventBus isolation: a raising subscriber must not break others.
  5. Policy sanity: DYSREGULATED -> BREATH command with intensity clamped
     to [0.1, 0.9]; SETTLED -> no command by default.

Run:  ./.venv/bin/python -m pytest tests/test_contracts.py -q
  or: ./.venv/bin/python tests/test_contracts.py
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.types import (  # noqa: E402
    EventBus,
    NERVOUS_STATES,
    RegulateCommand,
    SenseFrame,
    StateEstimate,
)


# --------------------------------------------------------------------------- #
# 1. Adapter tag contract: the RR series key the model reads
# --------------------------------------------------------------------------- #
RR_TAG_KEY = "rr_ms"   # SlidingModel._update reads frame.tags.get("rr_ms")


def _synthetic_rr(n=30, base=857.0):
    import math
    return [base + 20 * math.sin(i / 5) for i in range(n)]


def test_h10_emits_rr_ms_tag():
    """H10 (synthetic transport) must put the RR series in tags['rr_ms']."""
    from sense.h10 import H10Sense, _SyntheticTransport
    bus = EventBus()
    frames = []
    bus.subscribe(SenseFrame, frames.append)
    s = H10Sense("h10-t", bus, transport=_SyntheticTransport(_synthetic_rr(), period_s=0.01), hz=50)
    s.start()
    import time; time.sleep(0.6)
    s.stop()
    assert frames, "no frames emitted"
    with_rr = [f for f in frames if RR_TAG_KEY in (f.tags or {})]
    assert with_rr, (
        f"H10 frames missing tags['{RR_TAG_KEY}'] — the NeuroKit2 rich-HRV "
        "path in SlidingModel silently never fires"
    )
    rr = with_rr[-1].tags[RR_TAG_KEY]
    assert isinstance(rr, list) and len(rr) >= 2 and all(250 <= v <= 2000 for v in rr)
    assert "hr" in with_rr[-1].metrics and "hrv_rmssd" in with_rr[-1].metrics


def test_model_consumes_h10_rr_tag():
    """End-to-end: an H10 frame's tags['rr_ms'] must reach the model's RR buffer."""
    from core.model import SlidingModel
    bus = EventBus()
    estimates = []
    bus.subscribe(StateEstimate, estimates.append)
    model = SlidingModel("m-t", bus, window=4)
    # Feed frames exactly as the fixed H10 emits them.
    for i in range(12):
        frame = SenseFrame(
            source_id="h10-t",
            metrics={"hr": 70.0, "hrv_rmssd": 30.0},
            tags={"seq": i + 1, RR_TAG_KEY: _synthetic_rr(12)},
        )
        bus.publish(frame)
    model.close()
    assert estimates, "model produced no estimates from H10-style frames"
    # With >= 8 RR intervals buffered, the model must have tried NeuroKit2/
    # manual HRV enrichment: `present` includes 'rr'.
    last = estimates[-1]
    assert "rr" in last.values.get("present", ""), (
        "RR series did not reach the model — tag contract broken again"
    )


def test_muse_emits_rr_ms_tag():
    """Muse adapter (same contract) — smoke-checked via the tags it sets."""
    # MuseSense requires pylsl; assert on the constant used in _sample().
    import sense.muse as muse_mod
    src = open(muse_mod.__file__).read()
    assert 'self._tags = {"rr_ms"' in src, "Muse must keep tags['rr_ms']"


# --------------------------------------------------------------------------- #
# 2. Narrative guardrail: suffixed clinical terms are blocked
# --------------------------------------------------------------------------- #
def test_narrative_guard_blocks_suffixed_terms():
    from regulate.narrator import NarrativeOutput
    must_block = [
        "You are dysregulated today, let's settle together.",
        "Your system is activated, we can slow down.",
        "You have improved so much in this session.",
        "You seem stressed.",
        "This is a parasympathetic moment.",
        "The clinical picture suggests things are better.",
        "Anxiety is present here.",
        "You should relax now!",   # imperative + '!' + should
    ]
    for line in must_block:
        assert not NarrativeOutput._passes_guard(line), f"guard leaked: {line!r}"
    must_pass = [
        "This quiet space is yours. Let it hold you for a moment.",
        "Let's slow the pace together. There is no deadline here.",
        "We feel the calm here together. You can rest in it.",
        "A longer exhale, whenever you're ready. We're in no hurry.",
    ]
    for line in must_pass:
        assert NarrativeOutput._passes_guard(line), f"guard over-blocked: {line!r}"


# --------------------------------------------------------------------------- #
# 3. SessionStore durability: committed as recorded, survives a hard stop
# --------------------------------------------------------------------------- #
def test_session_store_durability(tmp_path=None):
    import sqlite3
    from store.session_store import SessionStore
    tmp = Path(tmp_path or tempfile.mkdtemp())
    db = tmp / "durability.db"
    bus = EventBus()
    store = SessionStore(bus, db, "t-src", "t-session")
    for i in range(5):
        bus.publish(SenseFrame(source_id="t-src", metrics={"hr": 70.0 + i}))
        bus.publish(StateEstimate(
            source_id="t-src", band=NERVOUS_STATES.SETTLED,
            confidence=0.8, values={"hrv_rmssd": 40.0},
        ))
        bus.publish(RegulateCommand(source_id="t-src"))
    # HARD CRASH: no store.close(), no final commit — simulate by opening
    # the db read-only in a fresh connection (WAL forces a checkpoint view).
    ro = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    frames = ro.execute("SELECT COUNT(*) FROM frames").fetchone()[0]
    ests = ro.execute("SELECT COUNT(*) FROM estimates").fetchone()[0]
    cmds = ro.execute("SELECT COUNT(*) FROM commands").fetchone()[0]
    ro.close()
    assert frames == 5 and ests == 5 and cmds == 5, (
        f"durability broken: frames={frames} ests={ests} cmds={cmds} "
        "(events must be committed as they arrive)"
    )
    store.close()


# --------------------------------------------------------------------------- #
# 4. EventBus isolation: one raising subscriber never breaks others
# --------------------------------------------------------------------------- #
def test_eventbus_isolation():
    bus = EventBus()
    seen = []
    def bad(_):
        raise RuntimeError("boom")
    bus.subscribe(StateEstimate, bad)
    bus.subscribe(StateEstimate, seen.append)
    bus.publish(StateEstimate(source_id="x", band=NERVOUS_STATES.SETTLED))
    assert len(seen) == 1, "a raising subscriber broke delivery to others"


# --------------------------------------------------------------------------- #
# 5. Policy sanity: clamped intensity, conservative defaults
# --------------------------------------------------------------------------- #
def test_policy_clamps_and_targets():
    from core.policy import SimplePolicy
    p = SimplePolicy("p-t")
    dys = StateEstimate(source_id="x", band=NERVOUS_STATES.DYSREGULATED,
                        confidence=5.0, values={})   # absurd confidence
    cmd = p.decide(dys)
    assert cmd is not None
    assert 0.1 <= cmd.intensity <= 0.9, "intensity escaped the clamp"
    assert cmd.target_state == NERVOUS_STATES.SETTLED
    settled = StateEstimate(source_id="x", band=NERVOUS_STATES.SETTLED,
                            confidence=0.9, values={})
    assert p.decide(settled) is None, "SETTLED must emit no command by default"


# --------------------------------------------------------------------------- #
# 6. Dyad rig: two H10s (facilitator + client) stay separated end-to-end
# --------------------------------------------------------------------------- #
def test_dyad_two_sources_stay_separated():
    """Two synthetic H10s -> one SlidingModel -> two independent band series.

    Wearer A arcs calm (HRV 55, HR 65); wearer B is activated (HRV 25, HR
    110). Interleaved on the bus, the model must keep their windows separate
    and attribute each estimate to its own source — the dyad rig depends on
    it (a facilitator's calm must never be diluted by a client's arousal).
    """
    from sense.h10 import H10Sense, _SyntheticTransport
    from core.model import SlidingModel

    def rr(base, jitter=6.0, n=30):
        import math, random
        random.seed(42)
        return [base + jitter * math.sin(i / 4) + random.random() * 4 for i in range(n)]

    bus = EventBus()
    estimates = []
    bus.subscribe(StateEstimate, estimates.append)
    model = SlidingModel("model", bus, window=8)

    # calm wearer (~65 bpm, healthy RMSSD) and aroused wearer (~110 bpm,
    # low RMSSD), interleaved on the bus at 20 Hz each.
    calm = H10Sense("h10-a", bus, transport=_SyntheticTransport(rr(920, jitter=25), period_s=0.05), hz=20)
    aroused = H10Sense("h10-b", bus, transport=_SyntheticTransport(rr(545, jitter=4), period_s=0.05), hz=20)
    calm.start(); aroused.start()
    import time; time.sleep(2.5)
    calm.stop(); aroused.stop()
    model.close()

    est_a = [e for e in estimates if e.source_id == "h10-a"]
    est_b = [e for e in estimates if e.source_id == "h10-b"]
    assert est_a and est_b, "one of the two wearers produced no estimates"
    # Estimates must be attributed to the SENSED source (not the model id).
    assert all(e.source_id != "model" for e in estimates), (
        "StateModel._handle overwrote the sensed source_id again — dyad "
        "attribution broken"
    )
    # The calm wearer's median HR must read well below the aroused wearer's.
    hr_a = sorted(e.values.get("hr", 0) for e in est_a)[len(est_a)//2]
    hr_b = sorted(e.values.get("hr", 0) for e in est_b)[len(est_b)//2]
    assert hr_a < hr_b, f"wearer windows contaminated: hr_a={hr_a} hr_b={hr_b}"
    # The aroused wearer (HR ~110 > HR_HI 95) must be ACTIVATED, and the calm
    # wearer (HR ~65, RMSSD high) must be SETTLED — no cross-contamination.
    bands_b = {e.band for e in est_b}
    assert NERVOUS_STATES.ACTIVATED in bands_b or NERVOUS_STATES.DYSREGULATED in bands_b, (
        f"aroused wearer read as {bands_b} — window contaminated by calm wearer"
    )
    bands_a = {e.band for e in est_a}
    assert NERVOUS_STATES.SETTLED in bands_a, (
        f"calm wearer read as {bands_a} — window contaminated by aroused wearer"
    )


def test_dyad_synchrony_helper():
    """_dyad_synchrony: agreement fraction on a synthetic co-estimate set."""
    from run_loop import _dyad_synchrony
    t0 = 1_000_000.0
    def est(src, band, ts):
        return StateEstimate(source_id=src, band=band, confidence=0.8,
                             values={}, timestamp=ts)
    obs = [
        est("h10-a", NERVOUS_STATES.SETTLED, t0 + 0),
        est("h10-b", NERVOUS_STATES.SETTLED, t0 + 1),      # agree
        est("h10-a", NERVOUS_STATES.ACTIVATED, t0 + 10),
        est("h10-b", NERVOUS_STATES.SETTLED, t0 + 11),     # disagree
        est("h10-a", NERVOUS_STATES.DYSREGULATED, t0 + 20),
        est("h10-b", NERVOUS_STATES.DYSREGULATED, t0 + 21),# agree
    ]
    agree, total, frac = _dyad_synchrony(obs, window_s=30.0)
    assert (agree, total) == (2, 3), f"expected (2,3), got ({agree},{total})"
    assert abs(frac - 2/3) < 1e-9


# --------------------------------------------------------------------------- #
def main() -> int:
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS  {t.__name__}")
        except Exception as e:
            failed += 1
            print(f"  FAIL  {t.__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())