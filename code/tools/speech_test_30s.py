"""30s speech test through the Shokz: narrator lines + timed pacing.

Streams invitational lines over 30 seconds (the loop's cadence — one
line every ~5-6s, like a session), so you can evaluate the register
over time, not just single lines. Ends with the closing dismissal.
"""
import subprocess
import time

LINES = [
    (0.0, "The world is listening. Take your seat."),
    (5.5, "Feel where you touch. Nothing to change yet."),
    (11.0, "A slower breath finds you. We follow it together."),
    (17.0, "Whatever is here, can be here. The quiet holds it."),
    (22.5, "You are the still point. The world turns around you."),
    (27.0, "And now the threshold closes. You take the quiet with you."),
]


def speak(line: str) -> None:
    subprocess.Popen(["say", "-v", "Ava", "-r", "145", line])


def main() -> None:
    print("30s speech test — 6 lines at session pacing, opening + 4 + dismissal")
    t0 = time.time()
    for at, line in LINES:
        wait = at - (time.time() - t0)
        if wait > 0:
            time.sleep(wait)
        print(f"[{time.time()-t0:5.1f}s] {line}")
        speak(line)
    time.sleep(max(0, 30 - (time.time() - t0)))
    print("done — 30s elapsed")


if __name__ == "__main__":
    main()