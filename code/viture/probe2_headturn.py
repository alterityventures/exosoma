#!/usr/bin/env python3
"""Probe 2: world-anchored dot + guided slow head-turns, H10 ECG + VITURE pose.

Design (within-session contrast, same conditions all phases):
  BASELINE   2 min  stillness, dot centered
  TURNS      3 min  guided: tone pings L/R alternating; client turns head to
             bring the anchored dot back toward center, at ~0.25 Hz (a slow
             comfortable sweep ~2 s each way = the rocking-entrainment rate)
  RECOVERY   2 min  stillness again

Everything logged with one host clock: pose (200+ Hz), ECG (130 Hz),
phase transitions, tone events. Analysis: RMSSD/HR per phase, breath peak.

Run:  python probe2_headturn.py <outdir>
"""

import asyncio
import csv
import ctypes
import json
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from probe1_stillness import ViturePose, record_h10  # noqa: E402

# ------------------------------------------------------------------ phases
BASELINE_S = 120
TURNS_S = 180
RECOVERY_S = 120

WS_PORT = 8799

PHASES = [("setup", 25), ("baseline", BASELINE_S), ("turns", TURNS_S),
          ("recovery", RECOVERY_S)]


async def yaw_server(pose, events):
    """Broadcast yaw + mode to the dot page; log phase/tone events."""
    import websockets

    clients = set()

    async def handler(ws):
        clients.add(ws)
        try:
            await ws.wait_closed()
        finally:
            clients.discard(ws)

    async with websockets.serve(handler, "127.0.0.1", WS_PORT):
        print(f"yaw bridge on ws://127.0.0.1:{WS_PORT}/yaw", flush=True)
        # recenter reference at start
        yield_ref = pose.samples[-1][2][2] if pose.samples else 0  # yaw
        ref = yield_ref
        last_mode = None
        while True:
            await asyncio.sleep(1 / 60)
            if pose.samples:
                yaw = pose.samples[-1][2][2]
                # unwrap near +/-180 to avoid jumps at the seam
                msg = {"yaw": yaw}
                if last_mode != events.get("mode"):
                    msg["mode"] = events.get("mode")
                    msg["count"] = events.get("count", "")
                    msg["recenter"] = events.get("recenter", False)
                    events["recenter"] = False
                    last_mode = events.get("mode")
                if clients:
                    data = json.dumps(msg)
                    await asyncio.gather(
                        *[c.send(data) for c in clients],
                        return_exceptions=True)


def tone(freq=520, dur_ms=180, vol=0.25):
    """Soft sine ping via afplay on a generated wav (stdlib)."""
    import math
    import struct
    import wave
    rate = 22050
    n = int(rate * dur_ms / 1000)
    with wave.open(str(BASE / "_tone.wav"), "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        for i in range(n):
            env = math.sin(math.pi * i / n) ** 2
            v = int(env * vol * 32767 * math.sin(2 * math.pi * freq * i / rate))
            f.writeframes(struct.pack("<h", v))
    subprocess.Popen(["afplay", str(BASE / "_tone.wav")])


async def run_session(outdir, pose, ecg_out, ev_out):
    events = {"mode": "setup", "count": "", "recenter": True}
    server = asyncio.create_task(yaw_server_wrapper(pose, events))

    # SETUP: window is already fullscreen on the glasses (Brave kiosk).
    print("SETUP: get comfortable, look straight ahead at the dot...",
          flush=True)
    ev_out.append(("phase", "setup", time.time()))
    await asyncio.sleep(25)
    events["recenter"] = True
    ev_out.append(("recenter", "pre-baseline", time.time()))

    print("starting BASELINE (2 min) — sit still, dot centered", flush=True)
    events["mode"] = "baseline"
    ev_out.append(("phase", "baseline", time.time()))
    await asyncio.sleep(BASELINE_S)

    print("TURNS (3 min): ping L, turn head left till dot centered; ping R...",
          flush=True)
    events["mode"] = "turns"
    ev_out.append(("phase", "turns", time.time()))
    direction = 1  # 1 = left ping, -1 = right ping
    n_turns = 0
    turn_end = time.time() + TURNS_S
    while time.time() < turn_end:
        tone(520 if direction == 1 else 430)
        ev_out.append(("tone", "L" if direction == 1 else "R", time.time()))
        n_turns += 1
        events["count"] = f"turn {n_turns}: {'L' if direction == 1 else 'R'}"
        direction = -direction
        # one sweep every 4 s = 0.25 Hz full cycle
        await asyncio.sleep(4.0)

    print("RECOVERY (2 min) — sit still", flush=True)
    events["mode"] = "recovery"
    ev_out.append(("phase", "recovery", time.time()))
    await asyncio.sleep(RECOVERY_S)
    ev_out.append(("phase", "end", time.time()))

    server.cancel()
    print("session complete", flush=True)


async def yaw_server_wrapper(pose, events):
    await yaw_server(pose, events)


def main():
    outdir = Path(sys.argv[1] if len(sys.argv) > 1 else
                  BASE.parent.parent / "data" / "probe2_headturn_run1")
    outdir.mkdir(parents=True, exist_ok=True)

    # Launch Brave kiosk fullscreen on the glasses (main display = origin 0,0)
    url = f"file://{BASE / 'probe2_dot.html'}"
    brave = ("/Applications/Brave Browser.app/Contents/MacOS/Brave Browser")
    subprocess.Popen([brave, "--new-window", "--kiosk", "--autoplay-policy=no-user-gesture-required", url])
    print("dot page launching fullscreen (kiosk) on the glasses", flush=True)
    time.sleep(4)

    pose = ViturePose()
    ecg_out = []
    stop_flag = threading.Event()
    h10_thread = threading.Thread(
        target=record_h10, args=(stop_flag, None, ecg_out), daemon=True)
    h10_thread.start()

    freq = pose.start()
    print(f"pose streaming at freq {freq}; H10 connecting...", flush=True)

    ev_out = []

    asyncio.run(run_session(outdir, pose, ecg_out, ev_out))

    pose.stop()
    stop_flag.set()
    time.sleep(2)

    with open(outdir / "poses.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t_host", "ts_device", "roll", "pitch", "yaw",
                    "qw", "qx", "qy", "qz"])
        for t, ts, d in pose.samples:
            w.writerow([f"{t:.4f}", ts] + [f"{x:.5f}" for x in d])
    with open(outdir / "ecg.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t_host", "ts_device", "uv"])
        for t, ts, v in ecg_out:
            w.writerow([f"{t:.4f}", ts, v])
    with open(outdir / "events.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["type", "detail", "t_host"])
        for typ, detail, t in ev_out:
            w.writerow([typ, detail, f"{t:.4f}"])

    print(f"pose: {len(pose.samples)}  ecg: {len(ecg_out)}  "
          f"events: {len(ev_out)} -> {outdir}")
    print("now run: python probe2_analyze.py", outdir)


if __name__ == "__main__":
    main()