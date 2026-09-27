"""Exosoma — simulated biometric sense source.

A device-agnostic SenseSource that generates synthetic SenseFrames so the whole
loop can be exercised end-to-end without any real hardware. It simulates a
recognisable arc: settled -> activated -> dysregulated -> settled, so you can
watch the model track state and the regulator emit breath commands.

Swapping this for a real adapter (Oura, Polar, Empatica, camera) is a matter of
writing a SenseSource that emits the same metric *names* from real hardware.
"""
from __future__ import annotations

import math
import time
from typing import Dict

from core.types import EventBus, ThreadedSenseSource


class SimulatedSense(ThreadedSenseSource):
    """Emits Synthetic frames at ~2 Hz on a background thread."""

    def __init__(self, source_id: str, bus: EventBus, hz: float = 2.0) -> None:
        super().__init__(source_id, bus)
        self.period = 1.0 / max(0.1, hz)

    def _pump(self) -> None:
        t0 = time.time()
        while not self._stop.is_set():
            self._emit_frame(self._sample(time.time() - t0))
            time.sleep(self.period)

    # -- the synthetic arc -------------------------------------------------- #
    # We drive a simple "story": settle for a while, spike to activated, spike
    # to dysregulated, then return to settled. The model should track this.
    def _sample(self, t: float) -> Dict[str, float]:
        # Base settled physiology.
        hrv = 45.0 + 3.0 * math.sin(t / 6.0)
        eda = 1.0
        hr = 70.0

        # Events at fixed times.
        if 30 <= t < 40:      # activated spike
            eda = 2.6
            hr = 105.0
            hrv = 28.0
        elif 50 <= t < 62:    # dysregulated
            eda = 3.4
            hr = 118.0
            hrv = 18.0
        elif 70 <= t < 80:    # settle back
            eda = 1.2
            hr = 68.0
            hrv = 52.0

        return {"hrv_rmssd": hrv, "eda": eda, "hr": hr, "breath_rate": 14.0}
