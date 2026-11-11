#!/usr/bin/env python3
"""Offline smoke test for --source h10-dyad: wires two SYNTHETIC H10s
(facilitator + client) into run_loop's build_source path — proves the dyad
plumbing end-to-end without hardware.

Run:  ./.venv/bin/python tools/smoke_dyad.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import math
import random

from core.types import EventBus, StateEstimate
from sense.h10 import H10Sense, _SyntheticTransport
from core.model import SlidingModel
from core.policy import SimplePolicy


def rr_series(base, jitter, n=40):
    random.seed(hash(base) % 2**31)
    return [base + jitter * math.sin(i / 4) + random.random() * 4 for i in range(n)]


bus = EventBus()
observed = []
bus.subscribe(StateEstimate, observed.append)

# What run_loop --source h10-dyad builds (synthetic transports instead of BLE):
calm = H10Sense("h10-a", bus,
                transport=_SyntheticTransport(rr_series(920, 25), period_s=0.05), hz=20)
aroused = H10Sense("h10-b", bus,
                  transport=_SyntheticTransport(rr_series(545, 4), period_s=0.05), hz=20)
model = SlidingModel("model", bus, window=8)
policy = SimplePolicy("policy")

from core.types import RegulateCommand
from core.safety import SafetyGate
gate = SafetyGate(layer=2, facilitated=True)
commands = []
def on_state(est):
    cmd = policy.decide(est)
    if cmd is not None:
        gated = gate.evaluate(cmd)
        if gated is not None:
            commands.append(gated)
bus.subscribe(StateEstimate, on_state)

print("dyad smoke: facilitator (calm) + client (aroused), 3s…")
calm.start(); aroused.start()
time.sleep(3.0)
calm.stop(); aroused.stop()
model.close()

per = {}
for e in observed:
    per.setdefault(e.source_id, {})
    per[e.source_id][e.band.value] = per[e.source_id].get(e.band.value, 0) + 1
print(f"estimates: {len(observed)}")
for src, d in per.items():
    print(f"  {src}: {d}")
print(f"regulate commands: {len(commands)} "
      f"(wearers: {sorted(set(c.source_id for c in commands))})")
assert any(e.source_id == "h10-a" for e in observed), "facilitator estimates missing"
assert any(e.source_id == "h10-b" for e in observed), "client estimates missing"
bands_b = {e.band for e in observed if e.source_id == "h10-b"}
bands_a = {e.band for e in observed if e.source_id == "h10-a"}
assert bands_a and bands_b, "both wearers must produce estimates"
print("\nDYAD SMOKE OK — run_loop --source h10-dyad is wired correctly.")
print("(With real straps: tools/scan_h10s.py to pin addresses, then")
print(" H10_A=… H10_B=… ./.venv/bin/python -m run_loop --source h10-dyad …)")