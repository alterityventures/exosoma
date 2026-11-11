"""Exosoma — narrative output (the LLM voice of the world).

THE DESIGN-PLACEMENT DELIBERATE DECISION (see exosoma-design.md §5):
The LLM does NOT classify state and does NOT decide interventions. Those stay
in the deterministic, explainable, trauma-safe core (SlidingModel + SimplePolicy).
The LLM is the *voice*: it consumes a RegulateCommand and renders invitational,
non-evaluative narrative language — the diegetic layer of the world.

Why this split is non-negotiable:
  * Safety (Instrument core). The regulation decision is a health-adjacent act
    that must be deterministic, auditable, and never overridden by model drift.
  * Latency. The physiological loop runs at ~1 Hz; a generate call is seconds.
  * Ethos. "The world is a mirror, not a judge."

HARDENING (this module):
  * IMMEDIATE template. `apply()` emits a deterministic, on-brand line
    synchronously — narrative is NEVER blocked on or dependent on the model.
    The LLM then *enriches* that moment on a worker thread, not governs it.
  * GUARDRAIL after generation. The LLM line is dropped and the template kept
    unless it passes: non-imperative (no command tone), not evaluative/clinical,
    reasonable length. This *enforces* the "never commands, never judges" core
    regardless of model drift.
  * DYSREGULATED = template only. The highest-risk state emits zero-latency,
    zero-drift deterministic prose — we deliberately do NOT call the LLM there.
    The model voice is used for calm/sustain moments where latency and drift
    are affordable.

Model: local-only via Ollama. No cloud, no account.
"""
from __future__ import annotations

import json
import re
import threading
import time
import urllib.request
from typing import Any, Dict, Optional, Set, Tuple

from core.registry import LOGGER
from core.types import EventBus, OutputDevice, RegulateCommand

OLLAMA_BASE = "http://localhost:11434"
# Realtime narrative voice: a SMALL model, not 12B (12B is 8GB resident + ~30s
# reasoning latency — wrong for a live loop). 4B/edge answers in ~1s in ~3GB.
MODEL = "gemma3:4b"
CONTEXT = 4096

# Deterministic, human-authored, on-brand lines per target state. Used (a) as
# the instantaneous emission and (b) as the guardrail fallback when the model
# drifts. Invitational, first-person-plural / second person, never commanding.
_TEMPLATES: Dict[str, list[str]] = {
    "settled": [
        "This quiet space is yours. Let it hold you for a moment.",
        "We feel the calm here together. You can rest in it.",
    ],
    "activated": [
        "Let's slow the pace together. There is no deadline here.",
        "A longer exhale, whenever you're ready. We're in no hurry.",
    ],
    "dysregulated": [
        "Take the next breath with me. There is no rush.",
        "We'll stay with you while this settles. Nothing is being asked of you.",
    ],
}
_DEFAULT_TEMPLATE = "Take the next breath with me. There is no rush."

# Forbidden lead-in verbs / tones (command imperative) to reject after generation.
_FORBIDDEN_LEADS = {
    "do", "you", "you're", "breathe", "inhale", "exhale", "relax", "stop",
    "stop.", "must", "should", "need", "now", "listen", "focus", "close",
}
# Clinical/evaluative jargon that breaks the diegetic frame. NOTE: stems are
# written WITHOUT a trailing \b so that any inflected form is caught — earlier
# versions used \b(stem)\b which let "dysregulated"/"activated"/"improved"
# slip through because the boundary doesn't match mid-word suffixes.
_CLINICAL_RE = re.compile(
    r"\b(dysregulat\w*|activat\w*|parasympathetic\w*|sympathetic\w*|clinical\w*|"
    r"therapist\w*|patient\w*|arousal|normal|abnormal|improv\w*|worse|bad|"
    r"stress\w*|anxious\w*|anxiety|calibrat\w*)\b",
    re.IGNORECASE,
)

_SYSTEM = (
    "You are the calm, non-judgmental voice of a co-regulation environment. "
    "The user's nervous system is being described to you by a deterministic "
    "classifier; your only job is to render a short, warm, INVITATIONAL line "
    "of narrative (2 sentences max, first-person-plural or second person, "
    "never imperative-commanding, never evaluative, never clinical) matched "
    "to the given state and intended modality. The user is never 'wrong'. "
    "Exosoma never commands — it offers. Avoid 'you should', 'do', or any "
    "imperative. Prefer 'let's', 'we', or 'whenever you're ready'."
)


class NarrativeOutput(OutputDevice):
    """Turns a RegulateCommand into invitational narrative: instant template,
    guardrailed LLM enrichment for calm states only."""

    def __init__(self, device_id: str, bus: EventBus,
                 model: str = MODEL,
                 base: str = OLLAMA_BASE,
                 timeout_s: float = 8.0,
                 cooldown_s: float = 15.0) -> None:
        super().__init__(device_id, bus)
        self.model = model
        self.base = base
        self.timeout_s = timeout_s
        self.cooldown_s = max(0.0, float(cooldown_s))
        # on_text(text, cmd, generated) — generated False = deterministic
        # template (instantaneous), True = LLM-enriched (guardrail-passed).
        self.on_text: Optional[Any] = None
        self._llm_blocked = 0   # count of guardrail rejections (for diagnostics)
        self._llm_calls = 0     # count of attempted LLM enrichments (for diagnostics/tests)
        self._lock = threading.Lock()
        # source_id -> (state, last_emitted_ts)
        self._last_emitted: Dict[str, Tuple[str, float]] = {}
        # Single-flight guard: at most one async LLM call per wearer at a time.
        self._inflight: Set[str] = set()

    @staticmethod
    def _effective_state(cmd: RegulateCommand) -> str:
        """Read the user's current classified state (`observed_state`), falling
        back to `target_state` only for legacy callers that omit `observed_state`."""
        obs = cmd.observed_state if cmd.observed_state is not None else cmd.target_state
        return obs.value if obs is not None else "settled"

    def apply(self, cmd: RegulateCommand) -> None:
        """Never block the loop: emit the deterministic template synchronously,
        then enrich on a worker thread if-and-only-if appropriate."""
        state = self._effective_state(cmd)
        src = cmd.source_id or self.device_id
        now = time.monotonic()

        with self._lock:
            prev = self._last_emitted.get(src)
            # Suppress identical-state chatter within cooldown_s; any state
            # transition (especially into dysregulated) always speaks immediately.
            if (
                self.cooldown_s > 0.0
                and prev is not None
                and prev[0] == state
                and (now - prev[1]) < self.cooldown_s
            ):
                return
            self._last_emitted[src] = (state, now)

        # 1) Immediate, deterministic emission — the loop never waits on a model.
        self._emit_template(cmd, state)
        # 2) Enrichment: only for calm/sustain states (never dysregulated, where
        #    latency + drift are unacceptable). Skipped entirely for DYSREGULATED.
        if state == "dysregulated":
            return

        with self._lock:
            if src in self._inflight:
                return
            self._inflight.add(src)

        threading.Thread(
            target=self._enrich_async, args=(cmd, state, src), daemon=True,
            name=f"narrative-{src}",
        ).start()

    # -- deterministic template -------------------------------------------- #
    def _emit_template(self, cmd: RegulateCommand, state: str) -> None:
        line = _TEMPLATES.get(state, [_DEFAULT_TEMPLATE])[0]
        LOGGER.info("narrative[%s] state=%s template -> %s",
                    self.device_id, state, line)
        self._push(line, cmd, generated=False)

    def _push(self, text: str, cmd: RegulateCommand, generated: bool) -> None:
        if self.on_text is not None:
            try:
                self.on_text(text, cmd, generated)
            except Exception:
                pass  # a UI callback must not break the loop

    # -- LLM enrichment (guardrailed) --------------------------------------- #
    def _enrich_async(self, cmd: RegulateCommand, state: str, src: str) -> None:
        try:
            with self._lock:
                self._llm_calls += 1
            try:
                line = self._render(cmd)
            except Exception as e:
                LOGGER.warning("narrative LLM failed (%s); keeping template", e)
                return
            if self._passes_guard(line):
                LOGGER.info("narrative[%s] state=%s enriched -> %s",
                            self.device_id, state, line)
                self._push(line, cmd, generated=True)
            else:
                self._llm_blocked += 1
                LOGGER.info("narrative guardrail blocked (count=%d): %r",
                            self._llm_blocked, line)
        finally:
            with self._lock:
                self._inflight.discard(src)

    @staticmethod
    def _passes_guard(text: str) -> bool:
        t = text.strip()
        if not t:
            return False
        # Not imperative/alarming: no trailing '!', no forbidden lead-in.
        if t.endswith("!"):
            return False
        first = t.split()[0].rstrip(".,;").lower()
        if first in _FORBIDDEN_LEADS:
            return False
        # Reasonable length (2 sentences max, ~40 words).
        if len(t.split()) > 40:
            return False
        # No clinical / evaluative jargon (breaks the diegetic frame).
        if _CLINICAL_RE.search(t):
            return False
        return True

    def _render(self, cmd: RegulateCommand) -> str:
        state = self._effective_state(cmd)
        target = cmd.target_state.value if cmd.target_state else "settled"
        modality = cmd.modality.value
        user = (
            f"The classifier reads the user's current state as '{state}' and we will "
            f"gently offer '{modality}' toward '{target}'. Write the narrative line "
            f"(no imperatives, no clinical terms, 2 sentences max)."
        )
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": _SYSTEM},
                {"role": "user", "content": user},
            ],
            "stream": False,
            "options": {"num_ctx": CONTEXT},
        }
        req = urllib.request.Request(
            f"{self.base}/v1/chat/completions",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
            body = json.loads(resp.read().decode())
        content = body["choices"][0]["message"]["content"].strip()
        if not content:
            raise ValueError("empty model response")
        return content
