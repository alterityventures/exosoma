"""Exosoma — Polar H10 chest-strap adapter (SenseSource).

Feeds the closed loop a clean ECG-grade HR + RR-interval stream from a Polar
H10 over BLE. The H10 is the design doc's "cheap, essential first buy": real-
time HR and HRV over a standard Bluetooth GATT Heart Rate Profile (0x180D),
ECG-grade accuracy, no app account, no cloud.

Why the H10 + phone-camera breath is the right RSA pairing:
  * One phone can't source both PPG (finger covers rear lens) and breath
    (front lens on chest) simultaneously. The H10 supplies clean HR/HRV over
    BLE while the phone camera reads breath — the two align for RSA coherence.

TRANSPORT (pluggable, testable without hardware):
  * BLE   -> bleak (async, real strap)
  * Synthetic -> a fake transport callback, used to exercise the metric code
    against a synthetic HR/RR series before the hardware arrives.
This lets us validate parsing + HRV here, and swap in the real BLE stream on
Tuesday.

Metrics emitted (the names SlidingModel + features.py understand):
    {'hr': 71.2, 'hrv_rmssd': 38.4}            (+ rri_ms in frame tags for NeuroKit2)

Requires:
  * a Polar H10 (worn, broadcasting), and
  * `bleak` for the real BLE path:  python3 -m pip install bleak
"""
from __future__ import annotations

import asyncio  # noqa: F401  (used by BleakH10Transport._subscribe_loop)
import threading
import time
from collections import deque
from typing import Callable, Optional

from core.registry import LOGGER
from core.types import EventBus, ThreadedSenseSource

# Heart Rate Measurement characteristic (standard GATT 0x180D).
HEART_RATE_SERVICE = "0000180d-0000-1000-8000-00805f9b34fb"
HEART_RATE_MEAS = "00002a37-0000-1000-8000-00805f9b34fb"
# Polar H10 typically advertises "Polar H10 XXXX".
SCAN_FILTER = "Polar H10"

HRV_WINDOW = 30  # rolling RR-interval window for RMSSD


class _SyntheticTransport:
    """Feeds a synthetic HR/RR series — validates the metric path w/o hardware."""

    def __init__(self, rr_ms: list[float], period_s: float = 1.0):
        self._rr = list(rr_ms)
        self._i = 0
        self._period = period_s
        self._stop = threading.Event()

    def connect(self, on_rr: Callable[[float], None]) -> threading.Thread:
        t = threading.Thread(target=self._emit, args=(on_rr,), daemon=True, name="h10-syn")
        t.start()
        return t

    def _emit(self, on_rr):
        while not self._stop.is_set() and self._i < len(self._rr):
            on_rr(self._rr[self._i]); self._i += 1
            time.sleep(self._period)
        if not self._stop.is_set():
            LOGGER.info("h10 synthetic series ended at %d/%d", self._i, len(self._rr))

    def disconnect(self):
        self._stop.set()


class H10Sense(ThreadedSenseSource):
    """Streams live HR + RR-derived HRV from a Polar H10.

    The transport is injected: pass a bleak-backed reader, or a synthetic one
    for offline testing. The metric logic (parse RR -> HR + RMSSD + rich HRV)
    lives here and is transport-agnostic.
    """

    capabilities = {"hr": float, "hrv_rmssd": float, "rri_ms": list}

    def __init__(self, source_id: str, bus: EventBus,
                 transport: Optional[object] = None,
                 hz: float = 1.0,
                 device_address: Optional[str] = None,
                 name: Optional[str] = None) -> None:
        super().__init__(source_id, bus)
        self.period = 1.0 / max(0.1, hz)
        self._ibi: deque = deque(maxlen=HRV_WINDOW)
        # transport is injected (bleak-backed in production, synthetic for tests)
        self._transport = transport
        # Multi-device: pin this adapter to one physical strap when given.
        self._device_address = device_address
        self._name = name

    # -- lifecycle -------------------------------------------------------- #
    def stop(self) -> None:
        super().stop()
        if self._transport:
            try:
                self._transport.disconnect()
            except Exception:
                pass

    # -- main loop (ThreadedSenseSource calls this) ------------------------ #
    def _pump(self) -> None:
        if self._transport is None:
            try:
                import bleak  # noqa: F401
                self._transport = BleakH10Transport(
                    self._on_rr, self._stop,
                    device_address=self._device_address, name=self._name)
            except Exception as e:
                LOGGER.error("h10 no transport and bleak unavailable: %s", e)
                self._stop.set()
                return
        try:
            self._transport.connect(self._on_rr)
        except Exception as e:
            LOGGER.warning("h10 transport error: %s (will not retry this start)", e)

    def _on_rr(self, rr_ms: float) -> None:
        """Called by the transport on each RR interval. Compute + emit.

        The RR series travels in the frame tags under the key `rr_ms` — the
        contract the SlidingModel's NeuroKit2 path reads (tags["rr_ms"]).
        Changing this key silently disables rich HRV; contract-test it."""
        if rr_ms and 250 <= rr_ms <= 2000:   # physiological IBI
            self._ibi.append(rr_ms)
        metrics: dict[str, float] = {}
        rr = list(self._ibi)
        if rr:
            metrics["hr"] = round(60000.0 / rr[-1], 1)
            hrv = self._rmssd()
            if hrv is not None:
                metrics["hrv_rmssd"] = round(hrv, 2)
            # RR series in tags for the model's NeuroKit2 path
            self._emit_frame(metrics, {"rr_ms": rr})

    def _rmssd(self) -> Optional[float]:
        rr = list(self._ibi)
        if len(rr) < 2:
            return None
        diffs = [b - a for a, b in zip(rr[:-1], rr[1:])]
        if not any(diffs):
            return 0.0
        return (sum(d * d for d in diffs) / len(diffs)) ** 0.5


class BleakH10Transport:
    """Real BLE reader for the Polar H10 using bleak (async under the hood).

    Subscribes to the Heart Rate Measurement (0x2a37) characteristic, decodes
    the standard HR + RR-interval flags, and calls `on_rr` per RR interval.
    No pairing or account required.

    MULTI-DEVICE: `device_address` (a MAC on Linux / a UUID on macOS) or an
    exact `name` pins this transport to ONE physical strap — two transports
    in one process stream two independent H10s (the dyad rig). When neither
    address nor name is given, the first "Polar H10" found in the scan wins.
    """

    def __init__(self, on_rr: Callable[[float], None], stop: threading.Event,
                 device_address: Optional[str] = None,
                 name: Optional[str] = None) -> None:
        self._on_rr = on_rr
        self._stop = stop
        self._address = device_address
        self._name = name

    def connect(self, on_rr: Callable[[float], None]) -> threading.Thread:
        # Real BLE connect; this is async with bleak. We wrap the connect +
        # notify-subscription in a thread for the sync adapter seam.
        def _run():
            import asyncio
            asyncio.run(self._subscribe_loop(on_rr))
        t = threading.Thread(target=_run, daemon=True, name="h10-ble")
        t.start()
        return t

    async def _subscribe_loop(self, on_rr):
        from bleak import BleakClient, BleakScanner
        # Resolve the target device: exact address, exact name, else first match.
        if self._address:
            device = await BleakScanner.find_device_by_address(self._address, timeout=20)
        elif self._name:
            device = await BleakScanner.find_device_by_filter(
                lambda d, ad: (d.name or "") == self._name, timeout=20)
        else:
            device = await BleakScanner.find_device_by_filter(
                lambda d, ad: ad and "Polar H10" in (d.name or ""), timeout=20)
        if device is None:
            raise RuntimeError(
                f"Polar H10 not found in 20s scan "
                f"(address={self._address!r}, name={self._name!r})")
        async with BleakClient(device) as client:
            def notify(_c, data):
                self._parse_hr(data, on_rr)
            await client.start_notify(HEART_RATE_MEAS, notify)
            while not self._stop.is_set():
                await asyncio.sleep(1.0)

    @staticmethod
    def _parse_hr(data: bytes, on_rr: Callable[[float], None]) -> None:
        if not data:
            return
        flags = data[0]
        # bit 0 = HR format (0 UINT8, 1 UINT16); bit 3 = RR intervals present
        hr_uint16 = bool(flags & 0x01)
        rr_present = bool(flags & 0x08)
        idx = 1
        if hr_uint16:
            idx += 2  # skip the 16-bit HR; we use RR for HR when present
        else:
            idx += 1
        if rr_present:
            # RR intervals are UINT16 in 1/1024 s units
            while idx + 1 < len(data):
                raw = data[idx] | (data[idx + 1] << 8)
                idx += 2
                rr_ms = raw / 1.024   # 1/1024 s -> ms
                on_rr(rr_ms)

    def disconnect(self):
        self._stop.set()


if __name__ == "__main__":
    # Offline smoke test: synthetic ~70bpm with some variability -> HR ~70, HRV>0
    import math
    import random
    from core.types import SenseFrame
    bus = EventBus()
    synth_rr = [round(857 + 20 * math.sin(i / 5) + 8 * random.random())
                for i in range(30)]
    t = _SyntheticTransport(synth_rr, period_s=0.05)
    s = H10Sense("h10-syn", bus, transport=t, hz=5.0)
    seen = []
    bus.subscribe(SenseFrame, lambda f: seen.append(f))
    s.start()
    time.sleep(1.5)
    s.stop()
    print(f"frames emitted: {len(seen)}")
    for fr in seen[:3]:
        print("  ", fr.metrics)
    if seen:
        last = seen[-1].metrics
        assert 55 <= last["hr"] <= 85, f"HR out of range: {last['hr']}"
        assert last.get("hrv_rmssd", 0) > 0, "HRV should be > 0"
        print("OK: HR~", last["hr"], "HRV~", round(last["hrv_rmssd"], 1))
    else:
        print("FAIL: no frames")
