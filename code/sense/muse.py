"""Exosoma — Muse 2 EEG headband realtime adapter (SenseSource).

Streams live EEG + heart rate from a Muse headband via the LOCAL TCP
bridge (tools/muse_tcp_bridge.py on 127.0.0.1:8845 — bleak/CoreBluetooth,
Classic 273e protocol, no LSL mesh, no vendor SDK; LSL's UDP transport proved
dead on this machine across pylsl 1.16/1.18). Emits SenseFrames whose metric
names the existing SlidingModel already understands, plus EEG features as
optional extras.

CRITICAL — what the Muse 2 actually has (verified against the official spec):
  4 EEG channels (AF7, AF8, TP9, TP10) at 256 Hz, 12-bit
  PPG heart rate (IR/Red/Green, 64 samples/s)  -> HR + HRV (RMSSD)
  3-axis accelerometer (52 Hz), gyroscope, thermistor
  NO EDA / galvanic skin sensor of any kind.

So the frame carries HR + HRV (from PPG) and EEG band-power. It does NOT carry
EDA — the simulator's `eda` metric has no hardware source on the Muse 2.
The SlidingModel is partial-signal tolerant, so omitting `eda` is fine.

Requires:
  * a Muse 2 broadcasting (on, worn), and
  * a Muse LSL bridge running on this Mac, e.g.:
      pipx install muselsl ; muselsl stream        # streams EEG + PPG + ACC
    (or the official Muse Player). Exposes the headband as LSL streams.
  * venv deps:  cd code && python3.11 -m venv .venv && ./.venv/bin/pip install -r requirements-dev.txt

DSP is real (numpy/scipy): Butterworth PPG bandpass + scipy peak detection
for HR/HRV; scipy Welch PSD for EEG band power. Requires the ../code venv.

Data model: LSL gives separate streams; EEG is a continuous 4-channel stream,
PPG a continuous stream. We collect an epoch of each, derive:
  hr           <- from PPG beats, float bpm
  hrv_rmssd    <- RR-interval RMSSD from PPG
  eeg_alpha    <- mean alpha band-power across the 4 EEG channels (optional)
  eeg_theta    <- mean theta band-power (optional)
  eeg_beta     <- mean beta band-power (optional)
  eeg_delta    <- mean delta band-power (optional)

The SlidingModel reads {hr, hrv_rmssd, eda, breath_rate}; hr + hrv_rmssd are
emitted (eda has no Muse source). eeg_* are additional named metrics.

LOCAL-FIRST / cloud-free: pylsl reads the headband over BLE on this machine;
nothing is uploaded to Muse, InteraXon, or any cloud. The optional Muse app /
Premium subscription are unnecessary for this integration.
"""
from __future__ import annotations

import math  # noqa: E402
import time  # noqa: E402
from collections import deque  # noqa: E402

from core.registry import LOGGER  # noqa: E402
from core.types import EventBus, ThreadedSenseSource  # noqa: E402

import json  # noqa: E402
import socket  # noqa: E402

BRIDGE_HOST = "127.0.0.1"
BRIDGE_PORT = 8845

PPG_SAMPLES = 64          # Muse PPG samples/s
HRV_WINDOW = 30           # RR intervals to keep for RMSSD
EEG_EPOCH = 4             # seconds of EEG to average for band powers


class MuseSense(ThreadedSenseSource):
    """Streams live EEG + HR/HRV from a Muse 2 via LSL."""

    capabilities = {
        "hr": float,
        "hrv_rmssd": float,
        "eeg_alpha": float,
        "eeg_theta": float,
        "eeg_beta": float,
        "eeg_delta": float,
    }

    def __init__(self, source_id: str, bus: EventBus, hz: float = 1.0,
                 timeout_s: float = 30.0) -> None:
        super().__init__(source_id, bus)
        self.period = 1.0 / max(0.1, hz)
        self.timeout_s = timeout_s
        self._rr: deque = deque(maxlen=HRV_WINDOW)

    # -- main loop (ThreadedSenseSource calls this) ------------------------ #
    def _pump(self) -> None:
        """Connect to the local TCP bridge, then capture until stop()."""
        self._sock = None
        t_end = time.time() + self.timeout_s
        while self._sock is None and time.time() < t_end:
            try:
                s = socket.create_connection((BRIDGE_HOST, BRIDGE_PORT), timeout=2.0)
                s.settimeout(0.5)
                self._sock = s
                LOGGER.info("muse: connected to TCP bridge %s:%s", BRIDGE_HOST, BRIDGE_PORT)
            except OSError:
                time.sleep(1.0)
        if self._sock is None:
            LOGGER.error(
                "muse: no TCP bridge on %s:%s after %ss. Start: "
                "./tools/muse_tcp_bridge.py", BRIDGE_HOST, BRIDGE_PORT, self.timeout_s)
            self._stop.set()
            return
        self._buf = b""
        self._ppg_rows: List[List[float]] = []
        self._eeg_rows: List[List[float]] = []
        while not self._stop.is_set():
            # drain the socket for one period, buffering rows
            t0 = time.time()
            while time.time() - t0 < self.period:
                try:
                    data = self._sock.recv(65536)
                    if not data:
                        raise OSError("bridge closed")
                    self._buf += data
                except socket.timeout:
                    continue
                except OSError:
                    self._stop.set()
                    break
                while b"\n" in self._buf:
                    line, self._buf = self._buf.split(b"\n", 1)
                    if not line.strip():
                        continue
                    try:
                        obj = json.loads(line)
                    except ValueError:
                        continue
                    if obj.get("kind") == "ppg":
                        self._ppg_rows.append([float(v) for v in obj.get("v", [])])
                    elif obj.get("kind") == "eeg":
                        self._eeg_rows.append([float(v) for v in obj.get("ch", [])])
            metrics = self._sample()
            if metrics:
                tags = getattr(self, "_tags", None) or {}
                self._emit_frame(metrics, tags)

    def _read_epoch_ppg(self) -> List[List[float]]:
        rows = self._ppg_rows
        self._ppg_rows = []
        return rows

    def _read_epoch_eeg(self) -> List[List[float]]:
        # Keep a rolling ~4s of EEG so Welch has enough data (256+ rows).
        rows = self._eeg_rows
        keep = 4 * 256
        self._eeg_rows = rows[-keep:] if len(rows) > keep else []
        return list(rows)

    def _rmssd(self) -> Optional[float]:
        rr = list(self._rr)
        if len(rr) < 2:
            return None
        diffs = [b - a for a, b in zip(rr[:-1], rr[1:])]
        if not any(diffs):
            return 0.0
        return (sum(d * d for d in diffs) / len(diffs)) ** 0.5

    # -- main loop --------------------------------------------------------- #
    def _sample(self) -> Dict[str, float]:
        metrics: Dict[str, float] = {}

        # PPG -> HR + HRV
        try:
            ppg = self._read_epoch_ppg()
            if ppg:
                # PPG -> HR + HRV (real DSP in _beats_to_rr_ms).  Muse PPG rows:
                # [timestamp, value0, value1, ...]; take the first value channel.
                vals = [row[1] for row in ppg if len(row) > 1]
                rr_ms = _beats_to_rr_ms(vals)
                for ms in rr_ms:
                    self._rr.append(ms)
                if rr_ms:
                    # BPM from latest RR interval
                    metrics["hr"] = round(60000.0 / rr_ms[-1], 1)
                hrv = self._rmssd()
                if hrv is not None:
                    metrics["hrv_rmssd"] = round(hrv, 2)
                # Carry the RR interval SERIES in the frame tags so the model
                # can run richer NeuroKit2 HRV (SDNN, LF/HF, nonlinear) that
                # needs the interval shape, not just the RMSSD scalar.
                self._tags = {"rr_ms": list(self._rr)}
            else:
                self._tags = None
        except Exception:
            pass  # no PPG frame this epoch; partial-signal tolerant

        # EEG -> band powers via Welch PSD (_eeg_band_powers).
        try:
            eeg = self._read_epoch_eeg()
            if eeg:
                powers = _eeg_band_powers(eeg)
                for band, val in powers.items():
                    metrics[band] = round(val, 6)
        except Exception:
            pass

        return metrics


# -- DSP ------------------------------------------------------------------ #
# Real implementations backed by numpy/scipy. PPG pulse peak detection and
# EEG spectral band power. Runs only when numpy/scipy are importable; the
# simulator path does not need them.

import math  # noqa: E402

_SR_PPG = 64          # Muse PPG sample rate (samples/s)
_SR_EEG = 256         # Muse EEG sample rate (Hz)
# PPG bandpass passband; heart rate 40-200 bpm => 0.67-3.33 Hz.
_PPG_FILTER = (0.8, 3.2)
_HR_MIN_MAX_MS = (300, 1500)   # reject RR > 200 bpm or < 40 bpm

_EEG_BANDS = {
    "delta": (1.0, 4.0),
    "theta": (4.0, 8.0),
    "alpha": (8.0, 13.0),
    "beta": (13.0, 30.0),
}


def _beats_to_rr_ms(ppg_vals: List[float]) -> List[float]:
    """Peak-detect a single-channel PPG trace, return inter-beat intervals in ms.

    Real DSP: a Butterworth band-pass isolates the pulse and scipy's find_peaks
    recovers the beats; intervals outside physiological bounds are dropped.
    """
    if len(ppg_vals) < _SR_PPG:  # need at least ~1s to see beats
        return []
    try:
        import numpy as np  # type: ignore
        from scipy.signal import butter, find_peaks, filtfilt  # type: ignore
    except Exception:
        return []  # DSP unavailable; model is partial-signal tolerant
    x = np.asarray(ppg_vals, dtype=float)
    if np.all(x == x[0]):  # flat / no pulse
        return []
    try:
        b, a = butter(2, _PPG_FILTER, btype="bandpass", fs=_SR_PPG)
        xf = filtfilt(b, a, x)
    except Exception:
        xf = x
    # find_peaks with a minimum separation of ~0.3s (200 bpm ceiling)
    peaks, _ = find_peaks(xf, distance=int(0.3 * _SR_PPG), prominence=np.ptp(xf) * 0.05)
    if len(peaks) < 2:
        return []
    rr = np.diff(peaks) * (1000.0 / _SR_PPG)  # samples -> ms
    # reject physiologically impossible intervals
    rr = [float(r) for r in rr if _HR_MIN_MAX_MS[0] <= r <= _HR_MIN_MAX_MS[1]]
    return rr


def _eeg_band_powers(eeg_rows: List[List[float]]) -> Dict[str, float]:
    """Mean absolute FFT band power across EEG channels (Welch PSD).

    Averages each channel's PSD in the four classic bands and returns a single
    value per band (mean across channels). This is research-grade enough for
    an initial Exosoma feature, not a clinical classifier.
    """
    if not eeg_rows:
        return {}
    try:
        import numpy as np  # type: ignore
        from scipy.signal import welch  # type: ignore
    except Exception:
        return {}
    # rows -> (n_samples, n_channels); average voltage over rows first to be
    # resilient to channel count, then compute one PSD.
    arr = np.asarray(eeg_rows, dtype=float)
    if arr.ndim != 2 or arr.shape[0] < 256:
        return {}  # need >= 1s of EEG (Muse runs at 256 Hz)
    ch = arr.mean(axis=1)  # mean across channels; (n_samples,)
    f, psd = welch(ch, fs=_SR_EEG, nperseg=min(_SR_EEG, len(ch)))
    out: Dict[str, float] = {}
    for band, (lo, hi) in _EEG_BANDS.items():
        m = (f >= lo) & (f < hi)
        if np.any(m):
            out[f"eeg_{band}"] = float(np.mean(psd[m]))
    return out
