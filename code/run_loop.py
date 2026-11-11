"""Exosoma — run the closed loop end-to-end with a simulated sense source.

Wires: Sense (simulator) -> Model (SlidingModel) -> Policy (SimplePolicy)
      -> Regulate (LoggingOutput). Runs for a duration and prints the state
      bands the model produced so you can see the loop track the synthetic
      settled -> activated -> dysregulated -> settled arc.

Run from exosoma/code:
    python3 -m run_loop
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
# Ensure `core`, `sense`, `regulate` are importable when run from exosoma/code.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from core.registry import LOGGER  # noqa: E402
from core.model import SlidingModel  # noqa: E402
from core.policy import SimplePolicy  # noqa: E402
from core.safety import SafetyGate  # noqa: E402
from core.types import EventBus, StateEstimate  # noqa: E402
from regulate.outputs import LoggingOutput  # noqa: E402
from sense.simulator import SimulatedSense  # noqa: E402

SOURCE_ID = "sim-001"
SESSION_ID = "session-demo"
MODEL = "gemma3:4b"   # realtime narrative voice (matches regulate/narrator.py; a
                       # small model, since 12B is too slow/large for the live loop)

def build_source(source: str, bus) -> list:
    """Wire SenseSource(s) from the `--source` flag. Returns a list (the
    dyad mode wires two).

    `sim`        -> SimulatedSense (default; synthetic arc, no hardware)
    `muse`       -> MuseSense via LSL (needs a running muselsl bridge + headband)
    `oura`       -> OuraSense via open_oura BLE (needs key + ring in range)
    `h10`        -> one Polar H10 (first found in scan)
    `h10-dyad`   -> TWO pinned Polar H10s (facilitator + client): set the
                    per-strap addresses via --h10-a/--h10-b or env H10_A/H10_B
                    (find them with tools/scan_h10s.py). Falls back to
                    "Polar H10"/"Polar H10 2" exact-name matching when the
                    addresses aren't given.
    """
    import os
    if source == "sim":
        return [SimulatedSense(SOURCE_ID, bus, hz=2.0)]
    if source == "muse":
        from sense.muse import MuseSense
        return [MuseSense("muse-001", bus, hz=1.0)]
    if source == "oura":
        from sense.oura import OuraSense
        return [OuraSense(
            "oura-001", bus,
            oura_bin=os.path.expanduser("~/exosoma/open_oura/target/release/oura"),
            key_file=os.path.expanduser("~/exosoma/open_oura/key.hex"),
        )]
    if source == "h10":
        from sense.h10 import H10Sense
        import os
        return [H10Sense("h10-a", bus, hz=1.0,
                        device_address=os.environ.get("H10_A") or None)]
    if source == "h10-dyad":
        from sense.h10 import H10Sense
        a = args_h10_a() or None
        b = args_h10_b() or None
        sources = []
        if a:
            sources.append(H10Sense("h10-a", bus, hz=1.0, device_address=a))
        else:
            sources.append(H10Sense("h10-a", bus, hz=1.0, name="Polar H10"))
        if b:
            sources.append(H10Sense("h10-b", bus, hz=1.0, device_address=b))
        else:
            sources.append(H10Sense("h10-b", bus, hz=1.0, name="Polar H10 2"))
        return sources
    raise ValueError(f"Unknown source: {source!r}")


def args_h10_a() -> str:
    import os
    return os.environ.get("H10_A", _ARG_H10_A or "")


def args_h10_b() -> str:
    import os
    return os.environ.get("H10_B", _ARG_H10_B or "")


# Set from the argparse block at import time (see bottom of file).
_ARG_H10_A = ""
_ARG_H10_B = ""


def main(duration_s: float = 95.0, source: str = "sim", narrate: bool = False,
         sessions_dir: str | None = None, label: str | None = None,
         binaural_dir: str | None = None, layer: int = 0,
         facilitated: bool = False, gate_cooldown_s: float = 0.0) -> None:
    bus = EventBus()
    observed: list[StateEstimate] = []
    session_id = f"{SOURCE_ID}-{int(time.time())}"  # unique per run

    # Hook a tiny probe so the runner sees what the model produced without
    # depending on the LoggingOutput (which proves REGULATE).
    def on_estimate(est: StateEstimate) -> None:
        observed.append(est)

    bus.subscribe(StateEstimate, on_estimate)

    # SENSE (one source, or two for the dyad rig)
    senses = build_source(source, bus)
    # MODEL — multi-wearer: per-source windows inside one SlidingModel
    model = SlidingModel(SOURCE_ID, bus, window=12)
    # POLICY decides a RegulateCommand per StateEstimate
    policy = SimplePolicy(SOURCE_ID)
    # SAFETY GATE — deterministic allowlist, intensity clamp, cooldown, opt-out
    gate = SafetyGate(
        layer=layer,
        facilitated=facilitated or source == "h10-dyad",
        min_interval_s=gate_cooldown_s,
    )

    # bridge policy -> safety gate -> bus
    def on_state(est: StateEstimate) -> None:
        cmd = policy.decide(est)
        if cmd is not None:
            gated = gate.evaluate(cmd)
            if gated is not None:
                bus.publish(gated)

    bus.subscribe(StateEstimate, on_state)

    # REGULATE
    output = LoggingOutput("output-sim", bus)
    binaural = None
    if binaural_dir:
        from regulate.binaural import BinauralPacing
        binaural = BinauralPacing("binaural", bus, binaural_dir)

    # SESSION RECORDER (the labeled dataset). When `sessions_dir` is set we
    # persist every frame/estimate/command to SQLite so the store can train
    # the personal classifier later. Local-first: never uploaded.
    store = None
    if sessions_dir:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from store.session_store import SessionStore
        db_path = Path(sessions_dir) / "exosoma-sessions.db"
        store = SessionStore(bus, db_path, SOURCE_ID, session_id)
        LOGGER.info("recording session %s to %s", session_id, db_path)

    # NARRATIVE (optional, local LLM voice of the world). Only attached when
    # `--narrate` is set. Instant template + guardrailed LLM enrichment, so the
    # loop never depends on the model. generated=False = deterministic template
    # (instantaneous); generated=True = LLM-enriched (guardrail-passed).
    narrative: list[str] = []
    narrative_enriched = 0
    narrator = None
    if narrate:
        from regulate.narrator import NarrativeOutput
        narrator = NarrativeOutput("narrative-gemma", bus, model=MODEL)
        def _on_narrative(text, cmd, generated):
            narrative.append(text)
            if generated:
                nonlocal narrative_enriched
                narrative_enriched += 1
            # Persist the delivered line so the store pairs (what the user was
            # given) with their self-report label (how it landed).
            if store is not None:
                obs = cmd.observed_state if cmd.observed_state is not None else cmd.target_state
                store.record_narrative(
                    obs.value if obs else "settled",
                    text, generated=generated, command_id=cmd.command_id,
                )
        narrator.on_text = _on_narrative

    LOGGER.info("Exosoma loop starting (source=%s, session=%s, narrate=%s)",
                source, SESSION_ID, narrate)
    for s in senses:
        s.start()
    time.sleep(duration_s)
    for s in senses:
        s.stop()

    # Report
    bands = {}
    per_source = {}
    for est in observed:
        bands[est.band.value] = bands.get(est.band.value, 0) + 1
        d = per_source.setdefault(est.source_id, {})
        d[est.band.value] = d.get(est.band.value, 0) + 1
    print("\n=== MODEL STATE TRACKING ===")
    for band, count in sorted(bands.items()):
        print(f"  {band:>14}: {count} estimates")
    if len(per_source) > 1:
        print("  (per source)")
        for src, d in per_source.items():
            top = ", ".join(f"{b}={c}" for b, c in sorted(d.items()))
            print(f"    {src:>10}: {top}")
        # Dyad synchrony estimate: do the two sources' band series track?
        sync = _dyad_synchrony(observed)
        if sync is not None:
            agree, total, pct = sync
            print(f"    synchrony: bands agree on {agree}/{total} "
                  f"co-estimates ({pct:.0%})")
    gate_stats = gate.summary()
    print(f"\n=== REGULATE OUTPUTS ({len(output.log)} commands; "
          f"gate allowed={gate_stats['allowed']} clamped={gate_stats['clamped']} blocked={gate_stats['blocked']}) ===")
    for cmd in output.log[:8]:
        obs_label = cmd.observed_state.value if cmd.observed_state else "-"
        print(f"  [{cmd.source_id}] {cmd.modality.value:>16}  intensity={cmd.intensity:.2f}  "
              f"dur={cmd.duration_s:.0f}s  observed={obs_label}  target={cmd.target_state.value if cmd.target_state else '-'}")
    if narrate:
        print(f"\n=== NARRATIVE ({len(narrative)} lines, {MODEL}) ===")
        print(f"  (instant template + guardrailed enrichment; "
              f"{narrative_enriched} enriched, {len(narrative)-narrative_enriched} template)")
        for line in narrative[:8]:
            print(f"  > {line}")
    if store is not None:
        # Attach the user's self-report label (the ground truth for ML) before
        # finalizing. Requires --sessions DIR + --label "...".
        if label:
            store.add_self_report(label)
            print(f"  label: {label!r}")
        ests = store.session_estimates()
        store.close()
        print(f"\n=== SESSION RECORDED ({session_id}) → {Path(sessions_dir) / 'exosoma-sessions.db'} ===")
        print(f"  estimates recorded: {len(ests)}")
    print("\nLoop complete.")


def _dyad_synchrony(observed: list[StateEstimate], window_s: float = 30.0):
    """Coarse agreement between the two wearers' band series.

    For each pair of estimates from different sources within `window_s`,
    count matching bands. Returns (agree, total, fraction) or None when
    there are never two sources. A session-level sanity number — real
    dyad analysis (cross-correlation of HRV/RSA, leader-follower lag) runs
    offline against the recorded frames in the session store.
    """
    pairs_a = [e for e in observed if e.source_id.endswith("-a")]
    pairs_b = [e for e in observed if e.source_id.endswith("-b")]
    if not pairs_a or not pairs_b:
        return None
    agree = total = 0
    for ea in pairs_a:
        # nearest-in-time estimate from the other wearer
        eb = min(pairs_b, key=lambda x: abs(x.timestamp - ea.timestamp))
        if abs(eb.timestamp - ea.timestamp) <= window_s:
            total += 1
            if ea.band == eb.band:
                agree += 1
    if total == 0:
        return None
    return agree, total, agree / total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Exosoma closed loop.")
    parser.add_argument("duration", nargs="?", type=float, default=95.0,
                        help="seconds to run (default: 95)")
    parser.add_argument("--source", choices=["sim", "muse", "oura", "h10", "h10-dyad"], default="sim",
                        help="sense source: sim (default) | muse (LSL) | oura | h10 | h10-dyad (two pinned H10s)")
    parser.add_argument("--h10-a", default=None, metavar="ADDR",
                        help="dyad: device address of strap A (facilitator); see tools/scan_h10s.py")
    parser.add_argument("--h10-b", default=None, metavar="ADDR",
                        help="dyad: device address of strap B (client); see tools/scan_h10s.py")
    parser.add_argument("--narrate", action="store_true",
                        help="attach local LLM (gemma3:4b) narrative voice")
    parser.add_argument("--sessions", default=None, metavar="DIR",
                        help="record session to SQLite in DIR (labels dataset)")
    parser.add_argument("--label", default=None, metavar="\"...\"",
                        help="attach a self-report label to the session (needs --sessions)")
    parser.add_argument("--binaural", default=None, metavar="DIR",
                        help="emit binaural-entrainment .wav files into DIR")
    parser.add_argument("--layer", type=int, default=0, choices=[0, 1, 2, 3, 4],
                        help="hardware/safety layer for SafetyGate allowlist (default: 0)")
    parser.add_argument("--facilitated", action="store_true",
                        help="enable facilitated session mode in SafetyGate")
    parser.add_argument("--gate-cooldown", type=float, default=0.0, metavar="SEC",
                        help="SafetyGate per-(wearer, modality) cooldown in seconds (default: 0)")
    args = parser.parse_args()
    _ARG_H10_A = args.h10_a or ""
    _ARG_H10_B = args.h10_b or ""
    # push into env so build_source's helpers see them cleanly
    import os as _os
    _os.environ.setdefault("H10_A", _ARG_H10_A)
    _os.environ.setdefault("H10_B", _ARG_H10_B)
    main(args.duration, source=args.source, narrate=args.narrate,
         sessions_dir=args.sessions, label=args.label,
         binaural_dir=args.binaural, layer=args.layer,
         facilitated=args.facilitated, gate_cooldown_s=args.gate_cooldown)
