"""A/B the narrative voice: gemma3:4b vs gemma4:e4b.

Renders the same RegulateCommands through both models via the same pathway
NarrativeOutput uses, timing each call. Prints latency + the prose for each
band so we pick the model that's (a) within the realtime budget and (b) nicer.

Run:  ./.venv/bin/python tools/ab_narrator.py
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.types import (  # noqa: E402
    EventBus,
    NERVOUS_STATES,
    REGULATE_MODALITIES,
    RegulateCommand,
)
from regulate.narrator import NarrativeOutput  # noqa: E402

# One case per nervous-state band, same work for both models.
CASES = [
    ("dysregulated", NERVOUS_STATES.DYSREGULATED, REGULATE_MODALITIES.BREATH),
    ("activated", NERVOUS_STATES.ACTIVATED, REGULATE_MODALITIES.BREATH),
    ("settled", NERVOUS_STATES.SETTLED, REGULATE_MODALITIES.AUDITORY_ENTRAINMENT),
]


def run(model: str, timeout_s: float, trials: int) -> None:
    n = NarrativeOutput("ab", EventBus(), model=model, timeout_s=timeout_s)
    print(f"\n===== {model} (timeout {timeout_s}s) =====")
    lats = []
    for name, state, mod in CASES:
        cmd = RegulateCommand(
            source_id="ab", modality=mod, target_state=state,
            intensity=0.5, duration_s=120,
            params={"pattern": "4-4-6"} if mod.value == "breath" else {"entrain": "alpha_10hz"},
        )
        best, best_dt = None, None
        for _ in range(max(1, trials)):
            t0 = time.time()
            txt = n._render(cmd)
            dt = time.time() - t0
            lats.append(dt)
            if best is None or dt < best_dt:
                best, best_dt = txt, dt
            time.sleep(1.0)
        print(f"\n[{name}] ({best_dt:.1f}s)  {best[:220]}")
    lats.sort()
    ntr = len(lats)
    print(f"\n  latency: median {lats[ntr//2]:.1f}s  min {lats[0]:.1f}s  max {lats[-1]:.1f}s  (n={ntr})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", default=["gemma3:4b", "gemma4:e4b"])
    ap.add_argument("--timeout", type=float, default=30.0)
    ap.add_argument("--trials", type=int, default=2)
    a = ap.parse_args()
    # Warm-up pass (load each model, discard timings) so the real runs are fair.
    for m in a.models:
        run(m, timeout_s=a.timeout, trials=1)
    print("\n################## WARM-UP DONE — TIMED RUNS ##################")
    for m in a.models:
        run(m, timeout_s=a.timeout, trials=a.trials)
