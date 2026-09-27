"""Exosoma — BinauralPacing (auditory-entrainment output device).

Synthesizes a binaural-beat audio recording for the `AUDITORY_ENTRAINMENT`
modality, driven by the `entrain` param in a RegulateCommand
(e.g. {"entrain": "theta_4hz"} or {"entrain": "alpha_10hz"}).

Binaural mechanism: present two slightly-offset carrier tones (one per ear);
the brain perceives a beat at the DIFFERENCE frequency and the EEG tends
toward that band. Pure-auditory binaural has NO photic-seizure risk (unlike
visual flicker — see output-modality-map.md). Common targets:
    delta   0.5-4 Hz   deep rest / sleep / nidra
    theta   4-8 Hz     light-sleep boundary, deep relaxation
    alpha   8-13 Hz    relaxed calm, focus
    beta    13-30 Hz   alert (NOT used here — over-arousing for regulation)

This device WRITES a .wav (no live-audio hardware dependency), so the seam is
real and testable offline. A future streamer (sounddevice/ffplay) can play it
live; the command→waveform+files contract below is what the world produces.
"""
from __future__ import annotations

import math
import struct
import wave
from pathlib import Path
from typing import Any, Dict, Optional

from core.registry import LOGGER
from core.types import EventBus, OutputDevice, RegulateCommand

# (label, beat_hz) for the entrain targets the policy may request.
ENTRAIN_BANDS: Dict[str, float] = {
    "theta_4hz": 4.0,
    "alpha_10hz": 10.0,
    "delta_1hz": 1.0,
    "alpha_8hz": 8.0,
}
CARRIER_R = 220.0      # right ear base carrier Hz
CARRIER_L = 220.0      # left ear base carrier Hz   (diff = beat target)
SAMPLE_RATE = 44100
_AMP = 0.25            # comfortable, non-startling


class BinauralPacing(OutputDevice):
    """Writes a binaural-beat .wav for the `entrain` param of a command."""

    def __init__(self, device_id: str, bus: EventBus, out_dir: str | Path,
                 play: bool = False) -> None:
        super().__init__(device_id, bus)
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.play = play  # if True, try to stream live; else just write file
        self.written: list[Path] = []
        # Sustained-tone state: the frequency currently "playing". We only
        # (re)synthesize a file when the target frequency CHANGES — a real
        # stimulator holds a continuous tone while the state persists, rather
        # than emitting a fresh file every loop tick.
        self._active_freq: float | None = None
        self._active_path: Path | None = None

    def apply(self, cmd: RegulateCommand) -> None:
        # Fire on any command that carries an `entrain` target (the policy
        # puts one on BREATH commands for DYSREGULATED/ACTIVATED) OR is a
        # pure AUDITORY_ENTRAINMENT command. This is how the world down-regs.
        entrain_requested = (cmd.modality.value == "auditory_entrainment"
                              or "entrain" in (cmd.params or {}))
        if not entrain_requested:
            return
        freq = self._target_hz(cmd.params or {})

        # Sustained-tone semantics: only (re)synthesize on a frequency CHANGE.
        if self._active_path is not None and freq == self._active_freq:
            LOGGER.info("binaural[%s] held %.1fHz (state persists; no new file)",
                        self.device_id, freq)
            if self.play:
                self._play(self._active_path)  # keep stream alive
            return

        # New frequency (or first): synthesize a fresh file for the duration.
        dur = max(1.0, cmd.duration_s)
        path = self._write_wav(freq, dur, cmd.command_id)
        self._active_freq = freq
        self._active_path = path
        self.written.append(path)
        LOGGER.info("binaural[%s] %.1fHz for %.0fs -> %s",
                    self.device_id, freq, dur, path)
        if self.play:
            self._play(path)

    # -- internals --------------------------------------------------------- #
    @staticmethod
    def _target_hz(params: Dict[str, Any]) -> float:
        entrain = str((params or {}).get("entrain", "alpha_10hz"))
        # accept either a named band or a raw Hz value like "alpha_10hz" / 6.5
        for label, hz in ENTRAIN_BANDS.items():
            if entrain == label:
                return hz
        m = __import__("re").match(r".*?(\d+(?:\.\d+)?)\s*hz", entrain)
        if m:
            return float(m.group(1))
        return 10.0  # safe default: alpha

    def _write_wav(self, beat_hz: float, dur_s: float, cmd_id: str) -> Path:
        """Generate the binaural waveform (left = f, right = f + beat) and
        save to a .wav. Beat frequency is the L/R carrier difference."""
        n = int(SAMPLE_RATE * dur_s)
        frames = bytearray()
        l_freq = CARRIER_L
        r_freq = CARRIER_L + beat_hz
        for i in range(n):
            t = i / SAMPLE_RATE
            # envelope: gentle fade-in/out to avoid clicks
            env = min(1.0, i / (0.25 * SAMPLE_RATE), (n - i) / (0.25 * SAMPLE_RATE))
            l = _AMP * env * math.sin(2 * math.pi * l_freq * t)
            r = _AMP * env * math.sin(2 * math.pi * r_freq * t)
            frames += struct.pack("<hh", int(l * 32767), int(r * 32767))
        path = self.out_dir / f"binaural-{beat_hz:g}hz-{cmd_id[:8]}.wav"
        with wave.open(str(path), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)  # 16-bit
            w.setframerate(SAMPLE_RATE)
            w.writeframes(bytes(frames))
        return path

    def _play(self, path: Path) -> None:
        """Best-effort playback via afplay (macOS, preinstalled)."""
        import subprocess
        try:
            subprocess.Popen(["afplay", str(path)], stdout=subprocess.DEVNULL)
        except Exception as e:
            LOGGER.warning("could not play %s: %s", path, e)


# helper so run_loop can resolve a band name -> hz if it wants
def band_hz(label: str) -> Optional[float]:
    return ENTRAIN_BANDS.get(label)
