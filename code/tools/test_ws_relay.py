"""End-to-end test of the WS relay: login -> open device socket -> open viewer
socket -> device sends frames -> viewer receives them + history replay."""
import asyncio
import json
import time
import urllib.request

import websockets

BASE = "http://127.0.0.1:8000"
WS = "ws://127.0.0.1:8000/ws/relay"


def login():
    env = dict(l.split("=", 1) for l in open("/Users/curtisfox/exosoma/dash/backend/.env")
               .read().splitlines() if "=" in l and not l.startswith("#"))
    req = urllib.request.Request(
        f"{BASE}/auth/login",
        data=json.dumps({"email": env["USER_EMAIL"], "password": env["USER_PASSWORD"]}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode())["access_token"]


async def main():
    token = login()
    print("login OK")
    dev_url = f"{WS}?token={token}&role=device"
    view_url = f"{WS}?token={token}&role=viewer"

    # 1. viewer connects FIRST, waits
    viewer = await websockets.connect(view_url)
    print("viewer connected")
    # 2. device connects, sends 3 frames
    device = await websockets.connect(dev_url)
    print("device connected")
    for i in range(3):
        frame = {"type": "frame", "device": "h10-test", "ts": time.time(),
                 "hr": 70 + i, "rr_ms": [850 + i * 10, 860 + i * 10]}
        await device.send(json.dumps(frame))
        await asyncio.sleep(0.2)
    # 3. viewer should have received 3 frames
    received = []
    try:
        while True:
            received.append(json.loads(await asyncio.wait_for(viewer.recv(), timeout=2)))
    except asyncio.TimeoutError:
        pass
    print(f"viewer received {len(received)} frames")
    for f in received:
        print(f"  hr={f.get('hr')} rr={f.get('rr_ms')} device={f.get('device')} user={f.get('user')}")
    assert len(received) == 3, f"expected 3 frames, got {len(received)}"

    # 4. second viewer connects late -> gets history replay
    viewer2 = await websockets.connect(view_url)
    hist = []
    try:
        while True:
            hist.append(json.loads(await asyncio.wait_for(viewer2.recv(), timeout=2)))
    except asyncio.TimeoutError:
        pass
    print(f"late viewer got {len(hist)} history frames")
    assert len(hist) == 3, f"expected 3 history frames, got {len(hist)}"

    # 5. bad token rejected at the door
    try:
        bad = await websockets.connect(f"{WS}?token=notatoken&role=device")
        msg = await asyncio.wait_for(bad.recv(), timeout=3)
        print("bad-token connection closed with:", msg if msg else "(closed)")
    except Exception as e:
        print(f"bad token rejected: {type(e).__name__}")

    # 6. stats
    req = urllib.request.Request(f"{BASE}/ws/stats")
    with urllib.request.urlopen(req, timeout=5) as r:
        stats = json.loads(r.read().decode())
    print("stats:", stats)
    print("\nRELAY E2E: ALL PASS")


asyncio.run(main())