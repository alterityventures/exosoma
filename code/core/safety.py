"""Exosoma — deterministic SafetyGate (philosophy.md §6/§7, exosoma-design.md §10).

Sits between Policy decisions and OutputDevice actuation. Nothing decided by a
policy or model reaches hardware or audio/visual channels without passing this
deterministic, auditable gate:

  1. Sacred opt-out / facilitator halt ("no is always a move"): blocks all
     actuation immediately when engaged.
  2. Layer & facilitation modality allowlists (output-modality-map.md):
       * Layer 0 (self-directed floor): BREATH, MOVEMENT, AUDITORY,
         AUDITORY_ENTRAINMENT, NONE.
       * Layer 1 (wearable/tactile): + VIBROTACTILE, VIBRO_BREATH, HAPTIC, and
         tactile-only VISUAL_BILATERAL (`params["variant"] == "tactile"`).
       * Layer 2+ (facilitated only): + ELECTRICAL_TVNS (Class IIa boundary) and
         photic VISUAL_BILATERAL (requires `photosensitive_screened=True`).
       * Layer 3+ (facilitated research only): + TACS.
  3. Intensity clamping: caps intensity by mode (self-directed <= 0.70,
     facilitated <= 0.90), tightens cap to <= 0.60 when the wearer is
     DYSREGULATED, and honors any stricter facilitator override.
  4. Rate-limiting / cooldown per (source_id, modality): prevents silicon from
     outrunning biological absorption (philosophy.md §2), while allowing
     immediate pass-through when `observed_state` escalates in urgency.
  5. Coerced-entrainment defense: detects rising synchrony paired with
     autonomic distress (falling HRV + rising HR or DYSREGULATED band) and
     downgrades group entrainment to gentle solo BREATH with a "spark" exit.
"""
from __future__ import annotations

import collections
import dataclasses
import threading
import time
from dataclasses import dataclass, field
from typing import Deque, Dict, Iterable, Optional, Set, Tuple

from core.registry import LOGGER
from core.types import NERVOUS_STATES, REGULATE_MODALITIES, RegulateCommand

# Modality staging sets (see output-modality-map.md §Risk/staging matrix)
LAYER_0_MODALITIES: Set[REGULATE_MODALITIES] = {
    REGULATE_MODALITIES.NONE,
    REGULATE_MODALITIES.BREATH,
    REGULATE_MODALITIES.MOVEMENT,
    REGULATE_MODALITIES.AUDITORY,
    REGULATE_MODALITIES.AUDITORY_ENTRAINMENT,
}

LAYER_1_MODALITIES: Set[REGULATE_MODALITIES] = LAYER_0_MODALITIES | {
    REGULATE_MODALITIES.VIBROTACTILE,
    REGULATE_MODALITIES.VIBRO_BREATH,
    REGULATE_MODALITIES.HAPTIC,
}

FACILITATED_L2_MODALITIES: Set[REGULATE_MODALITIES] = LAYER_1_MODALITIES | {
    REGULATE_MODALITIES.ELECTRICAL_TVNS,
    REGULATE_MODALITIES.VISUAL_BILATERAL,
}

FACILITATED_L3_MODALITIES: Set[REGULATE_MODALITIES] = FACILITATED_L2_MODALITIES | {
    REGULATE_MODALITIES.TACS,
}

_URGENCY_ORDER: Dict[NERVOUS_STATES, int] = {
    NERVOUS_STATES.ENTRAINED: 0,
    NERVOUS_STATES.SETTLED: 1,
    NERVOUS_STATES.ACTIVATED: 2,
    NERVOUS_STATES.DYSREGULATED: 3,
}


@dataclass(frozen=True)
class SafetyAuditEntry:
    """Immutable audit record of one gate evaluation."""
    timestamp: float
    command_id: str
    source_id: str
    modality: str
    allowed: bool
    clamped: bool
    reason: str
    original_intensity: float
    final_intensity: float


def detect_coerced_entrainment(
    synchrony: float,
    band: NERVOUS_STATES,
    hrv_delta_ms: float = 0.0,
    hr_delta_bpm: float = 0.0,
    sync_threshold: float = 0.75,
) -> bool:
    """Flag coerced entrainment when external/dyadic synchrony is high while
    the individual's autonomic state indicates distress rather than settling.

    Signature (review-2026-09-15.md §4):
      high synchrony (>= sync_threshold) AND
      (band is DYSREGULATED OR (falling HRV < -5 ms AND rising HR > +5 bpm)).
    """
    if synchrony < sync_threshold:
        return False
    if band == NERVOUS_STATES.DYSREGULATED:
        return True
    return hrv_delta_ms <= -5.0 and hr_delta_bpm >= 5.0


class SafetyGate:
    """Deterministic safety filter and facilitator override surface."""

    SELF_DIRECTED_MAX_INTENSITY = 0.70
    FACILITATED_MAX_INTENSITY = 0.90
    DYSREGULATED_MAX_INTENSITY = 0.60

    def __init__(
        self,
        layer: int = 0,
        facilitated: bool = False,
        photosensitive_screened: bool = False,
        min_interval_s: float = 0.0,
        audit_maxlen: int = 1000,
    ) -> None:
        if layer < 0 or layer > 4:
            raise ValueError(f"layer must be 0..4, got {layer}")
        self.layer = layer
        self.facilitated = facilitated
        self.photosensitive_screened = photosensitive_screened
        self.min_interval_s = max(0.0, float(min_interval_s))

        self._lock = threading.RLock()
        self._halted: bool = False
        self._halt_reason: str = ""
        self._override_modalities: Optional[Set[REGULATE_MODALITIES]] = None
        self._override_max_intensity: Optional[float] = None

        # (source_id, modality) -> (last_ts, last_urgency)
        self._last_pass: Dict[Tuple[str, REGULATE_MODALITIES], Tuple[float, int]] = {}
        self.audit_log: Deque[SafetyAuditEntry] = collections.deque(maxlen=audit_maxlen)

    # -- facilitator / user override API ----------------------------------- #
    def halt(self, reason: str = "opt_out") -> None:
        """Immediate stop: blocks all subsequent commands until resumed."""
        with self._lock:
            self._halted = True
            self._halt_reason = reason
            LOGGER.info("safety_gate HALT engaged (%s)", reason)

    def resume(self) -> None:
        """Clear halt and allow permitted commands again."""
        with self._lock:
            self._halted = False
            self._halt_reason = ""
            LOGGER.info("safety_gate HALT cleared")

    @property
    def is_halted(self) -> bool:
        with self._lock:
            return self._halted

    def set_facilitator_override(
        self,
        allowed_modalities: Optional[Iterable[REGULATE_MODALITIES]] = None,
        max_intensity: Optional[float] = None,
    ) -> None:
        """Restrict allowed modalities and/or cap maximum intensity mid-session."""
        with self._lock:
            self._override_modalities = (
                set(allowed_modalities) if allowed_modalities is not None else None
            )
            self._override_max_intensity = (
                max(0.0, min(1.0, float(max_intensity)))
                if max_intensity is not None
                else None
            )

    def clear_facilitator_override(self) -> None:
        with self._lock:
            self._override_modalities = None
            self._override_max_intensity = None

    # -- deterministic evaluation ------------------------------------------ #
    def allowed_modalities(self, params: Optional[dict] = None) -> Set[REGULATE_MODALITIES]:
        """Compute the base set of modalities permitted by layer + mode."""
        params = params or {}
        if not self.facilitated:
            # Self-directed mode never unlocks Layer 2+ clinical/electrical outputs,
            # even if hardware layer >= 2 is present.
            if self.layer <= 0:
                allowed = set(LAYER_0_MODALITIES)
            else:
                allowed = set(LAYER_1_MODALITIES)
                if params.get("variant") == "tactile":
                    allowed.add(REGULATE_MODALITIES.VISUAL_BILATERAL)
            return allowed

        # Facilitated mode
        if self.layer <= 0:
            allowed = set(LAYER_0_MODALITIES)
        elif self.layer == 1:
            allowed = set(LAYER_1_MODALITIES)
            if params.get("variant") == "tactile":
                allowed.add(REGULATE_MODALITIES.VISUAL_BILATERAL)
        elif self.layer == 2:
            allowed = set(FACILITATED_L2_MODALITIES)
        else:
            allowed = set(FACILITATED_L3_MODALITIES)

        # Photic bilateral stimulation carries photosensitive seizure risk:
        # require explicit screening unless running the tactile variant.
        if (
            REGULATE_MODALITIES.VISUAL_BILATERAL in allowed
            and params.get("variant") != "tactile"
            and not self.photosensitive_screened
        ):
            allowed.discard(REGULATE_MODALITIES.VISUAL_BILATERAL)

        return allowed

    def evaluate(self, cmd: RegulateCommand) -> Optional[RegulateCommand]:
        """Validate, clamp, or reject a proposed RegulateCommand.

        Returns a (possibly clamped/downgraded) copy of `cmd` if permitted, or
        `None` if blocked. Every call is recorded in `self.audit_log`.
        """
        with self._lock:
            now = cmd.timestamp or time.time()
            orig_i = float(cmd.intensity)

            # 1) Hard halt / opt-out
            if self._halted:
                self._record(now, cmd, False, False, f"halted:{self._halt_reason}", orig_i, 0.0)
                return None

            # 2) Coerced-entrainment safeguard: never sweep a distressed wearer
            #    into group entrainment; offer Spark opt-out + gentle breath.
            params = dict(cmd.params or {})
            obs = cmd.observed_state
            if params.get("coerced_entrainment"):
                safe_params = {
                    "pattern": "4-6",
                    "cue": "own-pace",
                    "role_offer": "spark",
                }
                clamped_i = min(max(0.1, orig_i), 0.35)
                downgraded = dataclasses.replace(
                    cmd,
                    modality=REGULATE_MODALITIES.BREATH,
                    intensity=clamped_i,
                    params=safe_params,
                )
                self._record(
                    now, downgraded, True, True,
                    "coerced_entrainment_downgrade_to_spark", orig_i, clamped_i,
                )
                return downgraded

            # 3) Layer / facilitation modality allowlist
            permitted = self.allowed_modalities(params)
            if self._override_modalities is not None:
                permitted &= self._override_modalities

            if cmd.modality not in permitted:
                self._record(
                    now, cmd, False, False,
                    f"modality_blocked:{cmd.modality.value}(layer={self.layer},facilitated={self.facilitated})",
                    orig_i, 0.0,
                )
                return None

            # 4) Cooldown / rate limit per (source_id, modality), bypassed if
            #    observed urgency increased (e.g. ACTIVATED -> DYSREGULATED).
            urgency = _URGENCY_ORDER.get(obs, 1) if obs is not None else 1
            key = (cmd.source_id, cmd.modality)
            if self.min_interval_s > 0.0 and key in self._last_pass:
                last_ts, last_urgency = self._last_pass[key]
                if (now - last_ts) < self.min_interval_s and urgency <= last_urgency:
                    self._record(now, cmd, False, False, "cooldown", orig_i, 0.0)
                    return None

            # 5) Deterministic intensity clamping
            cap = (
                self.FACILITATED_MAX_INTENSITY
                if self.facilitated
                else self.SELF_DIRECTED_MAX_INTENSITY
            )
            if obs == NERVOUS_STATES.DYSREGULATED:
                cap = min(cap, self.DYSREGULATED_MAX_INTENSITY)
            if self._override_max_intensity is not None:
                cap = min(cap, self._override_max_intensity)

            final_i = max(0.0, min(cap, orig_i))
            was_clamped = abs(final_i - orig_i) > 1e-9

            approved = (
                dataclasses.replace(cmd, intensity=final_i, params=params)
                if was_clamped
                else cmd
            )
            self._last_pass[key] = (now, urgency)
            self._record(
                now, approved, True, was_clamped,
                "clamped" if was_clamped else "ok",
                orig_i, final_i,
            )
            return approved

    def summary(self) -> Dict[str, int]:
        """Aggregate counts over the retained audit log."""
        with self._lock:
            allowed = sum(1 for e in self.audit_log if e.allowed)
            clamped = sum(1 for e in self.audit_log if e.clamped)
            blocked = sum(1 for e in self.audit_log if not e.allowed)
            return {"allowed": allowed, "clamped": clamped, "blocked": blocked}

    def _record(
        self,
        ts: float,
        cmd: RegulateCommand,
        allowed: bool,
        clamped: bool,
        reason: str,
        orig_i: float,
        final_i: float,
    ) -> None:
        self.audit_log.append(
            SafetyAuditEntry(
                timestamp=ts,
                command_id=cmd.command_id,
                source_id=cmd.source_id,
                modality=cmd.modality.value,
                allowed=allowed,
                clamped=clamped,
                reason=reason,
                original_intensity=orig_i,
                final_intensity=final_i,
            )
        )
