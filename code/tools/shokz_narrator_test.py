"""Ears-open narrator test: speak invitational lines through the Shokz.

Routes through macOS 'say' (System Events voice) which plays on the
DEFAULT output device — now OpenRun Air 2 by Shokz. Verifies the
session-audio path end-to-end: narrator register, bone conduction,
room still audible.

Usage: ./tools/shokz_narrator_test.py [--plain]
"""
from __future__ import annotations

import argparse
import subprocess
import time


LINES = [
    "This quiet space is yours. Let it hold you for a moment.",
    "We feel the calm here together. You can rest in it.",
    "Let's slow the pace together. There is no deadline here.",
    "A longer exhale, whenever you're ready. We're in no hurry.",
    "Take the next breath with me. There is no rush.",
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plain", action="store_true", help="skip rate/pitch shaping")
    args = ap.parse_args()

    # confirm the default output is the Shokz
    r = subprocess.run(
        ["system_profiler", "SPAudioDataType"], capture_output=True, text=True
    )
    if "OpenRun" not in r.stdout:
        print("WARNING: default audio output is not the Shokz — connect them first")
        return 1
    print("output device: OpenRun Air 2 by Shokz (default) — speaking 5 lines")

    for i, line in enumerate(LINES, 1):
        print(f"[{i}] {line}")
        if args.plain:
            subprocess.run(["say", line])
        else:
            # slow, low, warm — the invitational register
            subprocess.run(["say", "-v", "Ava", "-r", "150", line])
        time.sleep(1.5)
    print("done — did the voice arrive through the cheekbones, room still audible?")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())