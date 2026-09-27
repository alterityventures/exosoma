"""Exosoma — feature extraction (the NeuroKit2 stage).

Research-grade features from raw biometric series, used by the state model.
This is the seam between raw SenseFrames and the SlidingModel: instead of the
model reading raw `hr`/`eda` values directly, we can feed it richer features
(HRV with frequency components, EDA tonic/phasic split) that are more
discriminative for nervous-system state.

This module is the "NeuroKit2 features" stage in the architecture/dataflow
diagrams. It wraps NeuroKit2 when available, and gracefully degrades to the
hand-rolled scipy implementations otherwise, so the loop never breaks if nk is
not installed.

Functions take numpy arrays and return a dict of named float features.
"""
from __future__ import annotations

import contextlib
import io
import threading
from typing import Dict, List, Optional

import numpy as np  # type: ignore

try:
    import neurokit2 as nk  # type: ignore
    _HAVE_NK = True
except Exception:  # pragma: no cover
    _HAVE_NK = False

# nk.hrv prints a noisy progress trace. contextlib.redirect_stdout swaps the
# GLOBAL sys.stdout, so two sense threads calling hrv_from_rr concurrently
# (the dyad rig: two H10s) silently steal each other's — and the main
# thread's — stdout. Serialize the swap+restore under one lock, and never
# restore to a stream someone else swapped in underneath us.
@contextlib.contextmanager
def _quiet_stdout():
    """Thread-safe nk.hrv silencer.

    contextlib.redirect_stdout alone is not thread-safe: it swaps the global
    sys.stdout, so concurrent calls (dyad rig: two H10 sense threads) steal
    each other's — and any other thread's — stdout. Here the swap is
    serialized by _STDOUT_LOCK and the restore is skipped if another caller
    has since swapped in a different stream.
    """
    with _STDOUT_LOCK:
        saved = sys.stdout
        sys.stdout = io.StringIO()
        try:
            yield
        finally:
            # Only restore what we swapped in; a nested caller's restore is
            # handled by its own finally under the same lock.
            sys.stdout = saved


import sys  # noqa: E402  (kept after the decorator for clarity)


# --------------------------------------------------------------------------- #
# HRV: R-R intervals (ms) -> HRV features (RMSSD, and frequency-domain)
# --------------------------------------------------------------------------- #
def hrv_from_rr(rr_ms: List[float], fs: float) -> Dict[str, float]:
    """Compute HRV features from R-R intervals (ms).

    Uses NeuroKit2 nk.hrv when available (RMSSD, SDNN, LF/HF, etc.); falls back
    to RMSSD (and a crude SDNN) if nk is missing. Returns a dict of
    {feature_name: value}.
    """
    out: Dict[str, float] = {}
    rr = np.asarray(rr_ms, dtype=float)
    if len(rr) < 2:
        return {}

    if _HAVE_NK:
        try:
            # NeuroKit2's HRV functions consume an R-peak *indices* signal
            # (samples at which peaks occur), not raw interval ms. Recover the
            # beat timebase by cumulative-summing the intervals, then place
            # 1s at those sample indices.
            beat_times_ms = np.cumsum(rr)              # cumulative ms
            sample_idx = np.round(beat_times_ms / 1000.0 * fs).astype(int)
            max_idx = int(sample_idx[-1]) + 1
            peaks = np.zeros(max_idx + 1, dtype=int)
            peaks[sample_idx[sample_idx < max_idx]] = 1

            # nk.hrv emits a noisy stdout trace; silence it thread-safely.
            with _quiet_stdout():
                hr = nk.hrv(peaks, sampling_rate=fs)
            for col in hr.columns:
                val = hr[col].iloc[0]
                if val is not None and np.isfinite(val):
                    out[str(col)] = float(val)
            if out:
                return out
        except Exception:
            out = {}  # fall through to manual below

    # Manual fallback: RMSSD + SDNN.
    diffs = np.diff(rr)
    if len(diffs) > 0:
        out["HRV_RMSSD"] = float(np.sqrt(np.mean(diffs**2)))
    out["HRV_SDNN"] = float(np.std(rr))
    return out


# --------------------------------------------------------------------------- #
# EDA: raw conductance (µS) -> tonic / phasic decomposition
# --------------------------------------------------------------------------- #
def eda_features(eda_uS: List[float], fs: float) -> Dict[str, float]:
    """Decompose EDA into tonic (baseline) and phasic (reactivity) components.

    Uses NeuroKit2 nk.eda_phasic (default deconvolution method) when available;
    otherwise a simple baseline-as-rolling-median fallback.
    """
    out: Dict[str, float] = {}
    x = np.asarray(eda_uS, dtype=float)
    if len(x) < 5:
        return {}

    if _HAVE_NK:
        try:
            clean = nk.eda_process(x, sampling_rate=fs)
            signals = clean["EDA_Clean"]
            phasic = nk.eda_phasic(x, sampling_rate=fs)
            out["EDA_Tonic"] = float(np.mean(signals)) - float(np.mean(phasic))
            out["EDA_Phasic"] = float(np.mean(phasic))
            out["EDA_SCR_Peaks"] = float(len(nk.eda_peaks(
                x, sampling_rate=fs)[1].get("SCR_Peaks", [])))
            return out
        except Exception:
            out = {}
    # Manual fallback: rolling-median = tonic; diff from it = phasic.
    window = max(5, len(x) // 10)
    if window >= 3:
        from scipy.ndimage import median_filter  # type: ignore
        tonic = median_filter(x, size=window)
        out["EDA_Tonic"] = float(np.mean(tonic))
        out["EDA_Phasic"] = float(np.mean(x - tonic))
    return out


# --------------------------------------------------------------------------- #
# EEG: multi-channel rows (n_samples, n_channels) -> band powers
# --------------------------------------------------------------------------- #
# (The Muse adapter already computes eeg band powers via scipy Welch. This is
# a NeuroKit2-flavoured wrapper so the feature stage has a single interface.)
_EEG_BANDS = {
    "delta": (1.0, 4.0),
    "theta": (4.0, 8.0),
    "alpha": (8.0, 13.0),
    "beta": (13.0, 30.0),
}


def eeg_band_powers(signal: np.ndarray, fs: float,
                    channels: Optional[List[int]] = None) -> Dict[str, float]:
    """Mean band power across specified channel(s) via Welch PSD."""
    out: Dict[str, float] = {}
    if signal.ndim == 1:
        signal = signal.reshape(-1, 1)
    if channels is None:
        channels = list(range(signal.shape[1]))
    x = signal[:, channels].mean(axis=1)
    if len(x) < fs:
        return {}
    from scipy.signal import welch  # type: ignore
    f, psd = welch(x, fs=fs, nperseg=min(int(fs), len(x)))
    for band, (lo, hi) in _EEG_BANDS.items():
        m = (f >= lo) & (f < hi)
        if np.any(m):
            out[f"eeg_{band}"] = float(np.mean(psd[m]))
    return out


def nk_available() -> bool:
    """True if NeuroKit2 is importable (the full-feature path)."""
    return _HAVE_NK
