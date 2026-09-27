"""Exosoma — Oura Ring realtime adapter (SenseSource).

Wraps the `open_oura` Rust client (Th0rgal/open_oura) to stream live heart-rate
data straight from the ring over BLE — the local-first, cloud-free path that
aligns with Exosoma's data-minimization core.

The `live-hr` subcommand is a bounded one-shot (default 30s) that prints one
line per heartbeat:

    42 bpm (IBI 714 ms)

This adapter re-invokes the binary in a loop on a background thread, parses
each beat, computes HRV ourselves (RMSSD over the recent IBI window), and emits
SenseFrames with the metric names the model understands:

    {'hr': 71.2, 'hrv_rmssd': 38.4}

Oura does not expose EDA or breath rate over this path, so those metrics are
omitted — the SlidingModel has been made partial-signal tolerant to cope.

Requires:
  * the `oura` binary built (see open_oura/README) and discoverable, and
  * a 16-byte auth key file (obtained via `oura --key-file key.hex pair`).

Security notes (see libraries-and-security.md): BLE is the attack surface here.
The adapter is read-only (passive HR/IBI), holds its own key, and transmits
nothing — it only computes local metrics. Never commit the key file.
"""
from __future__ import annotations

import re
import subprocess
import time
from collections import deque
from typing import Optional

from core.types import EventBus, ThreadedSenseSource

# Matches "  42 bpm (IBI 714 ms)"
_LINE_RE = re.compile(r"^\s*(\d+)\s+bpm\s+\(IBI\s+(\d+)\s+ms\)\s*$")

# Number of recent IBI values to use for the RMSSD (HRV short-term window).
HRV_WINDOW = 30


class OuraSense(ThreadedSenseSource):
    """Streams live HR + computed HRV from an Oura ring via the open_oura CLI."""

    def __init__(
        self,
        source_id: str,
        bus: EventBus,
        oura_bin: str,
        key_file: str,
        seconds_per_shot: int = 20,
        hz: float = 1.0,
    ) -> None:
        super().__init__(source_id, bus)
        self.oura_bin = oura_bin
        self.key_file = key_file
        self.seconds_per_shot = max(1, seconds_per_shot)
        self.period = 1.0 / max(0.1, hz)

        # Rolling IBI history for HRV.
        self._ibi = deque(maxlen=HRV_WINDOW)

    # -- main loop (ThreadedSenseSource calls this) ------------------------ #
    def _pump(self) -> None:
        cmd = [
            self.oura_bin,
            "--key-file", self.key_file,
            "live-hr",
            "--seconds", str(self.seconds_per_shot),
        ]
        # Re-invoke live-hr repeatedly: it is a bounded one-shot that exits
        # after `seconds`, so the loop keeps the stream going.
        while not self._stop.is_set():
            try:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    text=True,
                )
                assert proc.stdout is not None
                for line in proc.stdout:
                    if self._stop.is_set():
                        break
                    metrics = self._parse_line(line)
                    if metrics:
                        self._publish(metrics)
                proc.wait(timeout=self.seconds_per_shot + 15)
            except Exception:
                # Ring may be out of range or BLE error; back off and retry
                # rather than crash the loop.
                if not self._stop.is_set():
                    time.sleep(2.0)

    # -- parsing / metric computation ------------------------------------- #
    def _parse_line(self, line) -> Optional[dict[str, float]]:
        m = _LINE_RE.match(line.strip())
        if not m:
            return None
        bpm = int(m.group(1))
        ibi_ms = int(m.group(2))
        self._ibi.append(float(ibi_ms))

        metrics: dict[str, float] = {"hr": float(bpm)}
        hrv = self._rmssd()
        if hrv is not None:
            metrics["hrv_rmssd"] = round(hrv, 2)
        return metrics

    def _rmssd(self) -> Optional[float]:
        """Root-mean-square of successive IBI differences (short-term HRV)."""
        ibi = list(self._ibi)
        if len(ibi) < 2:
            return None
        diffs = [b - a for a, b in zip(ibi[:-1], ibi[1:])]
        if not any(diffs):
            return 0.0
        return (sum(d * d for d in diffs) / len(diffs)) ** 0.5

    # -- throttle emission ------------------------------------------------ #
    def _publish(self, metrics: dict[str, float]) -> None:
        """Publish a SenseFrame to the bus with the sequence number."""
        self._emit_frame(metrics)
