"""Exosoma — a first-pass personal nervous-system model.

Consumes SenseFrames from any source, extracts features over a sliding window,
and maps them to a NERVOUS_STATES band. The thresholds here are placeholders
for a real model — the point is to define the seam cleanly:

  SenseFrames (arbitrary metrics) -> features -> StateEstimate (a band).

The model is device-agnostic: it reads whatever metric *names* are present in
the frame (hrv_rmssd, eda, hr, breath_rate) and ignores the rest. As long as an
adapter emits those names, the same model works with Oura, a chest strap, an
Empatica, or a simulator.
"""
from __future__ import annotations

import collections
import statistics
from typing import Any, Dict, Optional

from core.types import NERVOUS_STATES, SenseFrame, StateEstimate, StateModel


class SlidingModel(StateModel):
    """State estimate from HRV, EDA, HR and breath-rate features over a window.

    Placeholder rules (real thresholds come from calibration / research):
      - low HRV + high EDA  -> DYSREGULATED (sympathetic dominance)
      - high HR + high EDA  -> ACTIVATED
      - high HRV + low EDA  -> SETTLED
    This is intentionally readable and replaceable.

    MULTI-WEARER: buffers are keyed by frame.source_id, so any number of
    sensors (dyad rig: two Polar H10s — facilitator + client) each get an
    independent sliding window and produce their own StateEstimate. A frame
    from source A never contaminates source B's window.
    """

    FEATURE_NAMES = (
        "hrv_rmssd", "eda", "hr", "breath_rate",
        "eeg_alpha", "eeg_beta", "eeg_theta", "eeg_delta",
    )

    def __init__(self, source_id: str, bus, window: int = 30) -> None:
        super().__init__(source_id, bus)
        self.window = window
        # Per-source state: {source_id: {"buf": {name: deque}, "rr": deque}}
        self._sources: Dict[str, Dict[str, Any]] = {}

    def _state_for(self, source_id: str) -> Dict[str, Any]:
        """Get (or lazily create) the sliding-window state for one source."""
        st = self._sources.get(source_id)
        if st is None:
            st = {
                "buf": {name: collections.deque(maxlen=self.window)
                        for name in self.FEATURE_NAMES},
                # Rolling RR-interval series (ms) for richer NeuroKit2 HRV.
                "rr": collections.deque(maxlen=self.window * 8),
            }
            self._sources[source_id] = st
        return st

    # -- internals --------------------------------------------------------- #
    def _update(self, frame: SenseFrame) -> Optional[StateEstimate]:
        st = self._state_for(frame.source_id)
        buf = st["buf"]
        got_any = False
        for name in self.FEATURE_NAMES:
            val = frame.metrics.get(name)
            if val is not None:
                buf[name].append(val)
                got_any = True
        # RR-interval series from the frame tags (the "true" HRV raw data).
        rr_series = (frame.tags or {}).get("rr_ms")
        if rr_series:
            for ms in rr_series:
                if 250 <= ms <= 2000:  # physiologically plausible IBI
                    st["rr"].append(ms)
        if not got_any:
            return None
        feats = self._extract(st)
        if feats is None:
            return None  # not enough signal yet
        band = self._classify(feats)
        # The estimate is attributed to the SENSED source, not the model id.
        est = StateEstimate(
            source_id=frame.source_id,
            band=band,
            confidence=feats.get("confidence", 0.5),
            values=feats,
        )
        return est

    def _extract(self, st: Dict[str, Any]) -> Optional[Dict[str, float]]:
        buf, rr_ms = st["buf"], st["rr"]
        # Require at least ONE buffered feature (partial-signal tolerance):
        # a wearable like the Oura ring only emits HR + HRV, no EDA/breath.
        seen = [name for name in self.FEATURE_NAMES if buf[name]]
        if not seen:
            return None
        feats: Dict[str, float] = {}
        for name in self.FEATURE_NAMES:
            m = self._median(buf[name])
            if m is not None:
                feats[name] = m

        # Richer HRV via NeuroKit2 when we have a real RR-interval series.
        if len(rr_ms) >= 8:
            try:
                from core.features import hrv_from_rr
                nk_feats = hrv_from_rr(list(rr_ms), fs=1.0)
                # Pull the high-value HRV features into the estimate.
                for k in ("HRV_RMSSD", "HRV_SDNN", "HRV_LFn", "HRV_HFn", "HRV_LFHF"):
                    if k in nk_feats:
                        feats[k] = nk_feats[k]
                feats["hrv_source"] = "neurokit2"
            except Exception:
                feats.setdefault("hrv_source", "median")
        else:
            feats.setdefault("hrv_source", "median")

        feats["confidence"] = min(1.0, max(len(buf[n]) for n in seen) / self.window)
        feats["present"] = ",".join(seen + (["rr"] if len(rr_ms) >= 8 else []))
        return feats

    @staticmethod
    def _median(dq: collections.deque):
        if not dq:
            return None
        return statistics.median(dq)

    # -- state thresholds (population-informed priors) ---------------------- #
    # These are short-term resting HRV references (Nunan 2010/Shaffer 2014,
    # ~21k healthy adults; Lifelines cohort n=84,772 for age/sex norms).
    # Adult RMSSD: mean 42 ms (SD 15), range ~19-75. Median drops with age
    # (women 40-44y ~34ms, men similar; 55-59y ~22-27ms; 75+y ~15-16ms).
    #
    # DESIGN: we want a "normal resting adult" to read as SETTLED, not to be
    # flagged. So HRV_HI (comfortably settled) is set BELOW the healthy mean;
    # HRV_LO (definitely dysregulated) is set well below to avoid over-flagging
    # older adults whose baseline is naturally lower.
    #
    # EDA_* / HR_* are coarse placeholders pending real calibration.
    HRV_HI = 38.0    # above -> settled (comfortably below healthy mean 42)
    HRV_LO = 22.0    # below -> dysregulated (only the lowest tail; avoids
                     #          flagging older adults' normal vagal range)
    EDA_HI = 2.0     # above -> aroused (placeholders - calibrate)
    HR_HI = 95.0     # above -> activated (placeholders - calibrate)

    def _classify(self, feats: Dict[str, float]) -> NERVOUS_STATES:
        hrv = feats.get("hrv_rmssd")
        eda = feats.get("eda")
        hr = feats.get("hr")

        # Oura-only: no EDA. Use HRV + HR (the two metrics Oura exposes).
        if eda is None:
            if hrv is not None and hrv < self.HRV_LO and hr is not None and hr > self.HR_HI:
                return NERVOUS_STATES.DYSREGULATED
            if hr is not None and hr > self.HR_HI:
                return NERVOUS_STATES.ACTIVATED
            if hrv is not None and hrv >= self.HRV_HI:
                return NERVOUS_STATES.SETTLED
            return self._eeg_maybe_settled(feats)

        # Full-signal path (EDA present).
        if hrv is not None and hrv < self.HRV_LO and eda > self.EDA_HI:
            return NERVOUS_STATES.DYSREGULATED
        if eda > self.EDA_HI or (hr is not None and hr > self.HR_HI):
            return NERVOUS_STATES.ACTIVATED
        if hrv is not None and hrv >= self.HRV_HI and eda <= self.EDA_HI:
            return NERVOUS_STATES.SETTLED
        return NERVOUS_STATES.SETTLED

    # -- EEG-informed fallback ---------------------------------------------- #
    # The Muse headband emits band powers as named metrics. When the autonomic
    # signals are ambiguous or absent (partial-signal tolerance), an EEG state
    # can disambiguate: alpha dominance over high-frequency bands is a classic
    # relaxed/resting signature (eyes-closed calm), whereas pronounced beta
    # dominance (>2.5x alpha) indicates elevated cortical arousal -> ACTIVATED.
    # Conservative default: ambiguous ratios remain SETTLED, never DYSREGULATED.
    def _eeg_maybe_settled(self, feats: Dict[str, float]) -> NERVOUS_STATES:
        a = feats.get("eeg_alpha")
        b = feats.get("eeg_beta")
        if a is None or b is None:
            return NERVOUS_STATES.SETTLED
        if a > 0 and a >= 1.5 * b:  # alpha dominant vs beta -> relaxed
            return NERVOUS_STATES.SETTLED
        if b > 0 and a >= 0 and b > 2.5 * max(a, 1e-6):
            return NERVOUS_STATES.ACTIVATED
        return NERVOUS_STATES.SETTLED  # balanced / low confidence; do not elevate
