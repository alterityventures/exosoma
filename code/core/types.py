"""Exosoma — core type definitions.

The loop is SENSE -> MODEL -> REGULATE, driven by an event bus. Everything in
the system is expressed through three primitive types (SenseFrame, StateEstimate,
RegulateCommand) and a central EventBus that keeps producers and consumers
decoupled.

Nothing in this module imports any device, sensor, or hardware. It is the
abstract backbone that arbitrary adapters plug into.
"""
from __future__ import annotations

import threading
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional


# --------------------------------------------------------------------------- #
# Enumerations
# --------------------------------------------------------------------------- #
class NERVOUS_STATES(str, Enum):
    """The small set of state bands the model outputs. Not every possible numeric
    value — a handful of named bands the narrative/game can be written against."""
    DYSREGULATED = "dysregulated"   # high arousal / chaotic
    ACTIVATED = "activated"         # sympathetic, mobilised
    SETTLED = "settled"             # parasympathetic, calm
    ENTRAINED = "entrained"         # the co-regulation / group state


class REGULATE_MODALITIES(str, Enum):
    """The output channels. Maps onto the device landscape (electrical tVNS,
    vibrotactile, visual bilateral, breath pacing, movement, haptics, and
    auditory entrainment). These are the *languages the World speaks on
    demand* — chosen by the policy from the live nervous-system state."""
    BREATH = "breath"
    MOVEMENT = "movement"
    ELECTRICAL_TVNS = "electrical_tvns"
    VIBROTACTILE = "vibrotactile"
    VIBRO_BREATH = "vibro_breath"          # haptic pacing at a breath/HRV rhythm
    VISUAL_BILATERAL = "visual_bilateral"
    AUDITORY = "auditory"
    AUDITORY_ENTRAINMENT = "auditory_entrainment"  # binaural/isochronic brainwave target
    TACS = "tacs"  # transcranial AC electrical stimulation (nMod / tES) — scalp current entrainment
    HAPTIC = "haptic"
    NONE = "none"
    # TMS / iTBS is a documented FUTURE output (Layer 4), not a live modality:
    # wearable supra-threshold rTMS does not exist yet, and it is clinical/
    # facilitator-gated. See output-modality-map.md.


# --------------------------------------------------------------------------- #
# Primitive types
# --------------------------------------------------------------------------- #
@dataclass
class SenseFrame:
    """A single, timestamped bundle of raw biometric readings from one node.

    `metrics` is a free-form string->float map (e.g. {"hr": 72.1,
    "hrv_rmssd": 38.2, "eda": 1.4, "breath_rate": 12}). Arbitrary adapters
    populate whatever fields they can measure; the model consumes only the
    fields it is configured to understand. Unknown fields are kept and ignored.
    """
    source_id: str
    timestamp: float = field(default_factory=time.time)
    sequence: int = 0
    metrics: Dict[str, float] = field(default_factory=dict)
    # Optional derived hints a sensor may attach (e.g. a chest strap reporting
    # an already-computed breath phase). Always optional.
    tags: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = time.time()


@dataclass
class StateEstimate:
    """The model's output: a state band plus confidence and supporting detail.

    `values` carries the normalized / feature values the model produced so the
    narrative/game has more than just the band name to work with, yet never a
    raw biometric that could be judged or shamed — it is *descriptive*, not
    evaluative.
    """
    source_id: str
    band: NERVOUS_STATES
    confidence: float = 0.5          # 0..1
    values: Dict[str, float] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    model_version: str = "0.1.0"


@dataclass
class RegulateCommand:
    """A directive to an output device/modality.

    The system decides *which* modality and *what target*; the adapter decides
    *how* (hardware protocol). This is the seam that keeps Exosoma the "brain"
    and the devices the actors.

    `observed_state` carries the classified band that triggered this command
    (e.g. DYSREGULATED), distinct from `target_state` (the desired destination,
    typically SETTLED) so downstream safety gates and narrators never confuse
    where the user *is* with where the intervention invites them to go.
    """
    source_id: str
    modality: REGULATE_MODALITIES = REGULATE_MODALITIES.NONE
    intensity: float = 0.0           # 0..1
    duration_s: float = 0.0
    target_state: Optional[NERVOUS_STATES] = None
    observed_state: Optional[NERVOUS_STATES] = None
    params: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    command_id: str = field(default_factory=lambda: uuid.uuid4().hex[:10])


# --------------------------------------------------------------------------- #
# Event bus
# --------------------------------------------------------------------------- #
class EventBus:
    """Minimal publish/subscribe bus. Decouples sensing, modelling, and
    regulation so any adapter can be swapped without touching the others.

    Thread-safe enough for an initial codebase (a lock guards the subscriber set).
    """

    def __init__(self) -> None:
        self._subs: Dict[type, List[Callable[[Any], None]]] = {}
        self._lock = LockCompat()

    def publish(self, event: Any) -> None:
        subscribers = list(self._subs.get(type(event), []))
        for cb in subscribers:
            try:
                cb(event)
            except Exception:
                # A failing subscriber must not break the loop. In a fuller
                # build this would route to an error/telemetry channel.
                continue

    def subscribe(self, event_type: type, callback: Callable[[Any], None]) -> "Subscription":
        with self._lock:
            self._subs.setdefault(event_type, []).append(callback)
        return Subscription(self, event_type, callback)

    def unsubscribe(self, event_type: type, callback: Callable[[Any], None]) -> None:
        with self._lock:
            try:
                self._subs[event_type].remove(callback)
            except ValueError:
                pass


class Subscription:
    """Handle returned by subscribe(); lets a consumer drop its subscription."""

    def __init__(self, bus: EventBus, event_type: type, callback) -> None:
        self._bus, self._type, self._cb = bus, event_type, callback

    def cancel(self) -> None:
        self._bus.unsubscribe(self._type, self._cb)


# LockCompat: use threading.Lock on any platform. Kept as a tiny indirection so
# async backends could later slot in without churn.
from threading import Lock as LockCompat  # noqa: E402


# --------------------------------------------------------------------------- #
# Base classes for adapters
# --------------------------------------------------------------------------- #
class SenseSource:
    """Base class for any biometric input: a wearable, a camera, a simulator.

    Subclasses implement `start()` and emit SenseFrames via `_emit()`. They
    declare which metrics they can produce via `capabilities`.
    """
    capabilities: Dict[str, type] = {}

    def __init__(self, source_id: str, bus: EventBus) -> None:
        self.source_id = source_id
        self.bus = bus

    def start(self) -> None:
        raise NotImplementedError

    def stop(self) -> None:
        raise NotImplementedError

    def _emit(self, metrics: Dict[str, float], tags: Optional[Dict[str, Any]] = None) -> None:
        frame = SenseFrame(source_id=self.source_id, metrics=dict(metrics), tags=tags or {})
        self.bus.publish(frame)


class ThreadedSenseSource(SenseSource):
    """Standard lifecycle for any device that polls/computes on a background thread.

    All Exosoma input adapters (SimulatedSense, OuraSense, MuseSense, H10Sense)
    extend this so start/stop/thread teardown are written once, and each subclass
    only implements `_pump()` — read/poll the transport and emit SenseFrames via
    `_emit()`. Subclasses must NOT call `super().start()`'s thread logic twice; the
    lifecycle is: `start()` spawns a daemon thread that runs `_pump()` until
    `stop()` is called.
    """
    capabilities: Dict[str, type] = {}

    def __init__(self, source_id: str, bus: EventBus) -> None:
        super().__init__(source_id, bus)
        self._thread: Optional[threading.Thread] = None
        self._stop = threading.Event()
        self.seq = 0

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return  # already running
        self._thread = threading.Thread(
            target=self._pump, daemon=True, name=self.source_id + "-sense")
        self._stop.clear()
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def _pump(self) -> None:
        """The subclass's loop: read/poll its transport, emit SenseFrames.
        Must check `self._stop` periodically and exit when set."""
        raise NotImplementedError

    def _emit_frame(self, metrics: Dict[str, float], tags: Optional[Dict[str, Any]] = None) -> None:
        self.seq += 1
        tags = {"seq": self.seq, **(tags or {})}
        self._emit(metrics, tags)


class StateModel:
    """Base class for the personal nervous-system model.

    Consumes SenseFrames, produces StateEstimates. Subclasses implement
    `_update(frame)` returning a StateEstimate (or None if not enough signal yet).
    The model is stateless externally: all its memory lives inside `_update`
    on the instance.
    """

    def __init__(self, source_id: str, bus: EventBus) -> None:
        self.source_id = source_id
        self.bus = bus
        self._sub = bus.subscribe(SenseFrame, self._handle)

    def _handle(self, frame: SenseFrame) -> None:
        estimate = self._update(frame)
        if estimate is not None:
            # The estimate is attributed to whatever source the model set —
            # normally the SENSED source (frame.source_id), so multi-wearer
            # rigs (dyad: two H10s) keep one band series per person. Only
            # fall back to the model id when the model didn't set one.
            if not getattr(estimate, "source_id", None):
                estimate.source_id = self.source_id
            self.bus.publish(estimate)

    def _update(self, frame: SenseFrame) -> Optional[StateEstimate]:
        raise NotImplementedError

    def close(self) -> None:
        self._sub.cancel()


class Regulator:
    """Base class for any output device/modality.

    Consumes StateEstimates and decides whether to emit a RegulateCommand. In
    the full system a *Policy* would sit between model and regulator to choose
    the modality; for the first pass the regulator can carry a simple policy.
    """

    def __init__(self, source_id: str, bus: EventBus) -> None:
        self.source_id = source_id
        self.bus = bus
        self._sub = bus.subscribe(StateEstimate, self._handle)

    def _handle(self, estimate: StateEstimate) -> None:
        command = self._decide(estimate)
        if command is not None:
            self.bus.publish(command)

    def _decide(self, estimate: StateEstimate) -> Optional[RegulateCommand]:
        raise NotImplementedError

    def close(self) -> None:
        self._sub.cancel()


class OutputDevice:
    """Base class for an actual actuator (tVNS unit, vibration band, etc.).

    Receives RegulateCommands, maps them to hardware. For simulated/testing
    outputs, the default implementation just logs.
    """

    def __init__(self, device_id: str, bus: EventBus) -> None:
        self.device_id = device_id
        self.bus = bus
        self._sub = bus.subscribe(RegulateCommand, self._handle)

    def _handle(self, cmd: RegulateCommand) -> None:
        self.apply(cmd)

    def apply(self, cmd: RegulateCommand) -> None:
        raise NotImplementedError

    def close(self) -> None:
        self._sub.cancel()
