"""Exosoma dash — WebSocket relay for remote capture devices (Path 1).

A capture device (phone running the testbed with Web Bluetooth, an ESP32
puck, any contract-speaking client) connects and streams RAW frames:

    {"type": "frame", "device": "h10-a", "ts": 1763..., "hr": 71.2,
     "rr_ms": [857, 861, ...]}        # rr optional

The relay is a DUMB PIPE by design: no feature extraction, no banding, no
persistence — all of that belongs to the central point's model stack
(code/core). The relay only:
  * authenticates (same JWT as the REST API — token in the query string,
    because browser WebSocket cannot set headers)
  * echoes frames to every connected RELAY VIEWER (type: "viewer")
  * keeps a small rolling buffer so a late viewer gets recent history
  * counts devices/frames for /health-style observability

Contract (see code/tests/test_contracts.py and the PhoneFrame schema):
frames carry `rr_ms` — the RR-interval series in ms. The capture device
parses standard GATT 0x2A37; everything else is done centrally.
"""
from __future__ import annotations

import asyncio
import json
import time
from collections import deque
from typing import Deque, Dict, Set

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from .security import AuthError, ROLE_ADMIN, ROLE_USER, decode_token, require_role

router = APIRouter()

# Rolling frame history so late-attached viewers see the recent past.
HISTORY_MAX = 600  # ~10 min at 1 fps per device

_state_lock = asyncio.Lock()
_devices: Set[WebSocket] = set()      # capture devices (may send frames)
_viewers: Set[WebSocket] = set()      # viewers (receive frames, send nothing)
_history: Deque[dict] = deque(maxlen=HISTORY_MAX)
_counts = {"frames": 0, "devices": 0, "viewers": 0}


def _auth_from_token(token: str) -> dict:
    try:
        decoded = decode_token(token)
    except AuthError as e:
        raise AuthError(str(e)) from e
    require_role(decoded, (ROLE_ADMIN, ROLE_USER))
    return decoded


@router.websocket("/ws/relay")
async def relay_ws(
    websocket: WebSocket,
    token: str = Query(...),
    role: str = Query("device"),   # "device" | "viewer"
):
    # Authenticate BEFORE accepting the socket: reject unknowns at the door.
    try:
        user = _auth_from_token(token)
    except AuthError:
        await websocket.close(code=4401, reason="invalid or expired token")
        return

    await websocket.accept()
    ws = websocket
    user_id = user.get("sub", "?")

    async with _state_lock:
        if role == "viewer":
            _viewers.add(ws)
        else:
            _devices.add(ws)
        _counts["devices"] = len(_devices)
        _counts["viewers"] = len(_viewers)

    try:
        if role == "viewer":
            # Send the rolling history first so the viewer's charts are warm.
            for frame in list(_history):
                await ws.send_json(frame)
        # device or viewer: if a viewer sends anything, we ignore it; devices
        # stream frames. Both directions use the same loop.
        while True:
            raw = await ws.receive_text()
            try:
                msg = json.loads(raw)
            except (ValueError, TypeError):
                continue
            if msg.get("type") != "frame":
                continue  # dumb pipe: only frames cross
            # Normalize minimally: ts + device identity from the token's user.
            frame = {
                "type": "frame",
                "device": str(msg.get("device", "unknown"))[:40],
                "user": user_id,
                "ts": float(msg.get("ts", time.time())),
                "hr": msg.get("hr"),
                "rr_ms": msg.get("rr_ms") or [],
                "relay_ts": time.time(),
            }
            _history.append(frame)
            _counts["frames"] += 1
            # Fan out to all viewers (and other devices) — best effort,
            # one slow socket must never stall the stream.
            dead: list = []
            payload = json.dumps(frame)
            for peer in list(_viewers) + list(_devices):
                if peer is ws:
                    continue
                try:
                    await peer.send_text(payload)
                except Exception:
                    dead.append(peer)
            for d in dead:
                async with _state_lock:
                    _viewers.discard(d)
                    _devices.discard(d)
                    _counts["devices"] = len(_devices)
                    _counts["viewers"] = len(_viewers)
    except WebSocketDisconnect:
        pass
    finally:
        async with _state_lock:
            _devices.discard(ws)
            _viewers.discard(ws)
            _counts["devices"] = len(_devices)
            _counts["viewers"] = len(_viewers)


@router.get("/ws/stats")
async def relay_stats() -> dict:
    """Observability: current relay occupancy (no auth — counts only)."""
    return {"frames_total": _counts["frames"],
            "devices": _counts["devices"], "viewers": _counts["viewers"],
            "history_len": len(_history)}