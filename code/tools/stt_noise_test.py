"""Dictation noise test: capture from the default mic (Shokz) and transcribe locally.

Records N seconds from the default input device, runs faster-whisper locally,
prints the transcript with timing. Play background audio (music/talk) while
speaking to test noise rejection.

Usage: python tools/stt_noise_test.py [seconds]
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SECONDS = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0

# --- capture from default input device via CoreAudio (soxi/ffmpeg fallback) ---
import subprocess

WAV = "/tmp/stt_test.wav"

# Use macOS `sox` if present, else ffmpeg (both free), else fall back to
# the Hermes-managed venv's sounddevice if installed.
def capture():
    for cmd in [
        ["sox", "-d", "-r", "16000", "-c", "1", WAV, "trim", "0", str(SECONDS)],
        ["ffmpeg", "-y", "-f", "avfoundation", "-i", ":0", "-ar", "16000",
         "-ac", "1", "-t", str(SECONDS), WAV],
    ]:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=SECONDS + 15)
            if r.returncode == 0 and Path(WAV).exists():
                return f"captured via {cmd[0]}"
            print(f"{cmd[0]} failed: {r.stderr[-200:]}", file=sys.stderr)
        except FileNotFoundError:
            continue
    return None


print(f"recording {SECONDS}s from default mic (Shokz) — speak, and have background noise playing")
t0 = time.time()
how = capture()
print(f"capture: {how or 'FAILED'} in {time.time()-t0:.1f}s")

if not how:
    sys.exit(1)

# --- transcribe with faster-whisper (local) ---
try:
    from faster_whisper import WhisperModel
except ImportError:
    print("faster-whisper not installed — run: pip install faster-whisper", file=sys.stderr)
    sys.exit(1)

t1 = time.time()
model = WhisperModel("base", device="cpu", compute_type="int8")
segments, info = model.transcribe(WAV, language="en")
text = " ".join(s.text.strip() for s in segments)
print(f"transcribed in {time.time()-t1:.1f}s:")
print("-" * 60)
print(text)
print("-" * 60)
print(f"detected language: {info.language} (p={info.language_probability:.2f})")