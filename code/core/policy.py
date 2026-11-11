"""Exosoma — policy: model-to-modality mapping.

Given a StateEstimate the policy returns a RegulateCommand choosing a modality
and an intensity — the "brain" that selects among the output modalities
(breath, auditory entrainment, vibro-breath, bilateral, tVNS) based on the
nervous-system state band. The seam stays: the policy does the *deciding*, the
device adapters do the *how*.

This policy is deliberately conservative and safe:
  * DYSREGULATED  -> breath pacing (calm-down) + gentle auditory entrainment
  * ACTIVATED     -> breath pacing, lighter + alpha entrainment to settle
  * SETTLED       -> gentle alpha entrainment to *sustain* calm (optional;
                     kept low-intensity, and returns None if no signal)
  * ENTRAINED     -> no intervention (group state already optimal)

Every branch emits invitational, non-evaluative intent only. Modalities map
to `REGULATE_MODALITIES` (see output-modality-map.md for the full taxonomy).
"""
from __future__ import annotations

from core.types import (
    NERVOUS_STATES,
    REGULATE_MODALITIES,
    RegulateCommand,
    StateEstimate,
)


class SimplePolicy:
    """Maps a state band to a regulate directive. Stateless; emits commands."""

    def __init__(self, source_id: str, sustain_settled: bool = False) -> None:
        self.source_id = source_id
        # When True, SETTLED emits a gentle alpha-entrainment "sustain"
        # command; when False (conservative default), SETTLED = no output —
        # a relaxed user is never over-stimulated.
        self.sustain_settled = sustain_settled

    def decide(self, estimate: StateEstimate) -> RegulateCommand | None:
        """Return a RegulateCommand, or None if no intervention is warranted.
        Conservative: never forces anything; low intensity by default."""
        band = estimate.band
        intensity = max(0.1, min(0.9, float(estimate.confidence)))
        # Attribute the command to the sensed wearer (dyad: h10-a vs h10-b),
        # falling back to the policy's own source_id only if unset.
        wearer_id = estimate.source_id or self.source_id

        if band == NERVOUS_STATES.DYSREGULATED:
            # Calm-down: breath pacing + gentle theta/delta entrainment for
            # down-regulation (sleep/nidra-adjacent). tVNS is NOT auto-driven
            # here — that stays facilitator-gated (see modality map).
            return RegulateCommand(
                source_id=wearer_id,
                modality=REGULATE_MODALITIES.BREATH,
                intensity=intensity * 0.6,          # gentle, not forced
                duration_s=120.0,
                target_state=NERVOUS_STATES.SETTLED,
                observed_state=band,
                params={
                    "pattern": "4-4-6", "cue": "inhale-hold-exhale",
                    "entrain": "theta_4hz",         # soft theta for down-reg
                },
            )

        if band == NERVOUS_STATES.ACTIVATED:
            # Settle: breath pacing, lighter + alpha entrainment to calm focus.
            return RegulateCommand(
                source_id=wearer_id,
                modality=REGULATE_MODALITIES.BREATH,
                intensity=intensity * 0.35,
                duration_s=60.0,
                target_state=NERVOUS_STATES.SETTLED,
                observed_state=band,
                params={"pattern": "4-6", "cue": "longer-exhale",
                        "entrain": "alpha_10hz"},
            )

        if band == NERVOUS_STATES.SETTLED:
            # Sustain calm: gentle alpha entrainment (optional; off by default
            # to avoid over-stimulating an already-calm state).
            if self.sustain_settled:
                return RegulateCommand(
                    source_id=wearer_id,
                    modality=REGULATE_MODALITIES.AUDITORY_ENTRAINMENT,
                    intensity=intensity * 0.2,       # very gentle
                    duration_s=120.0,
                    target_state=NERVOUS_STATES.SETTLED,
                    observed_state=band,
                    params={"entrain": "alpha_10hz", "level": "subtle"},
                )
            return None

        # ENTRAINED (group state already optimal) -> no intervention needed.
        return None
