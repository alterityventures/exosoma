"""Exosoma — Muse TCP bridge v3 (Classic 273e protocol, macOS, bleak).

LSL's UDP mesh is broken on this machine (push->pull dead even in-process
across pylsl 1.16/1.18 — liblsl transport vs macOS 26 firewall). So the
bridge speaks a trivial local TCP line protocol instead: MORE local-first
(loopback only, no UDP mesh, no firewall surface), zero extra deps.

Serves on 127.0.0.1:8845. One JSON object per line:
  {"t":<epoch>,"kind":"eeg","ch":[tp9,af7,af8,tp10]}     256 Hz rows
  {"t":<epoch>,"kind":"ppg","v":[ambient,ir,red]}         64 Hz rows
  {"t":<epoch>,"kind":"acc","v":[x,y,z]}                  52 Hz rows
  {"t":<epoch>,"kind":"telem","battery":<mV-ish raw>}     ~1 Hz

sense/muse.py connects as a plain TCP client. Multiple consumers OK
(small fan-out server).

Usage:
    ./tools/muse_tcp_bridge.py [--name Muse-23F6] [--port 8845] [--list]
"""
from __future__ import annotations

import argparse
import asyncio
import json
import struct
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bleak import BleakScanner  # noqa: E402

BASE = "273e{:04x}-4c4d-454d-96be-f03bac821358"
CTRL = BASE.format(0x0001)
EEG_CHARS = [BASE.format(0x0003), BASE.format(0x0004), BASE.format(0x0005), BASE.format(0x0006)]
ACC_CHAR = BASE.format(0x000a)
PPG_CHARS = [BASE.format(0x000f), BASE.format(0x0010), BASE.format(0x0011)]
PPG_LABELS = ["ambient", "ir", "red"]
TELEM_CHAR = BASE.format(0x000B)
EEG_SCALE = 0.48828125  # uV per LSB


def cmd(s: str) -> bytes:
    return bytes([len(s) + 1] + [ord(c) for c in s] + [0x0A])


def unpack_eeg_12bit(data: bytes) -> list[float]:
    """One channel, 12-bit BE packed -> uV samples (12 per packet, 20 bytes)."""
    out = []
    for i in range(0, len(data) - 2, 3):
        b0, b1, b2 = data[i], data[i + 1], data[i + 2]
        v = (b0 << 16) | (b1 << 8) | b2
        x = (v >> 12) & 0xFFF
        y = v & 0xFFF
        if i + 3 < len(data):  # second sample only when bytes remain
            out.append((x - 2048) * EEG_SCALE)
        out.append((y - 2048) * EEG_SCALE)
    return out


async def scan() -> list[tuple[str, str]]:
    devs = await BleakScanner.discover(timeout=10.0)
    return [(d.name, d.address) for d in devs if d.name and d.name.startswith("Muse")]


class Fanout:
    """Tiny asyncio TCP fan-out server for JSON lines."""

    def __init__(self, port: int):
        self.port = port
        self.clients: set = set()

    async def start(self):
        server = await asyncio.start_server(self._on_client, "127.0.0.1", self.port)
        print(f"TCP fan-out listening on 127.0.0.1:{self.port}")
        return server

    async def _on_client(self, reader, writer):
        self.clients.add(writer)
        print(f"consumer connected ({len(self.clients)} total)")
        try:
            while True:
                if await reader.read(1024) == b"":
                    break
        except Exception:
            pass
        finally:
            self.clients.discard(writer)
            print(f"consumer gone ({len(self.clients)} total)")

    def publish(self, obj: dict) -> None:
        line = json.dumps(obj) + "\n"
        data = line.encode()
        dead = []
        for w in self.clients:
            try:
                w.write(data)
            except Exception:
                dead.append(w)
        for w in dead:
            self.clients.discard(w)


async def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default=None)
    ap.add_argument("--address", default=None)
    ap.add_argument("--port", type=int, default=8845)
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    if args.list:
        found = await scan()
        for n, a in found:
            print(f"{n}  {a}")
        return 0 if found else 1

    name, address = args.name, args.address
    if not address:
        if not name:
            found = await scan()
            if not found:
                print("no Muse advertising")
                return 1
            name, address = found[0]
        else:
            devs = await BleakScanner.discover(timeout=10.0)
            address = next((d.address for d in devs if d.name == name), None)
    if not address:
        print(f"Muse {name} not found")
        return 1

    fan = Fanout(args.port)
    await fan.start()

    from bleak import BleakClient

    eeg_buf: list[list[float]] = [[], [], [], []]
    counts = {"eeg": 0, "ppg": 0, "acc": 0}
    battery = [None]

    def on_eeg(idx: int):
        def h(_, data: bytearray):
            vals = unpack_eeg_12bit(bytes(data))
            eeg_buf[idx].extend(vals)
            while all(len(b) > 0 for b in eeg_buf):
                row = [b.pop(0) for b in eeg_buf]
                fan.publish({"t": time.time(), "kind": "eeg", "ch": row})
                counts["eeg"] += 1
        return h

    def on_ppg(idx: int):
        def h(_, data: bytearray):
            vals = []
            for i in range(0, len(data) - 2, 3):
                v = (data[i] << 16) | (data[i + 1] << 8) | data[i + 2]
                vals.append(v & 0xFFFFFF)
            for v in vals:
                fan.publish({"t": time.time(), "kind": "ppg", "v": [v, 0.0, 0.0]})
                counts["ppg"] += 1
        return h

    def on_acc(_, data: bytearray):
        samples = []
        for i in range(0, len(data) - 5, 6):
            x, y, z = struct.unpack(">hhh", bytes(data[i:i + 6]))
            samples.append((x, y, z))
        for x, y, z in samples:
            fan.publish({"t": time.time(), "kind": "acc", "v": [x, y, z]})
            counts["acc"] += 1

    def on_telem(_, data: bytearray):
        if len(data) >= 2:
            battery[0] = struct.unpack(">H", bytes(data[0:2]))[0]
            fan.publish({"t": time.time(), "kind": "telem", "battery": battery[0]})

    print(f"connecting to {name} @ {address} ...")
    async with BleakClient(address) as client:
        print("connected:", client.is_connected)

        await client.start_notify(CTRL, lambda s, d: None)
        await client.write_gatt_char(CTRL, cmd("h"), response=False)
        print("halt sent")
        await asyncio.sleep(0.5)

        for i, u in enumerate(EEG_CHARS):
            await client.start_notify(u, on_eeg(i))
        print("EEG subscribed")
        await client.start_notify(ACC_CHAR, on_acc)
        print("ACC subscribed")
        await client.start_notify(TELEM_CHAR, on_telem)
        print("telemetry subscribed")
        for i, u in enumerate(PPG_CHARS):
            try:
                await client.start_notify(u, on_ppg(i))
                print(f"PPG subscribed ({PPG_LABELS[i]})")
            except Exception as e:
                print(f"PPG {PPG_LABELS[i]} unavailable: {e}")

        await asyncio.sleep(0.5)
        await client.write_gatt_char(CTRL, cmd("d"), response=False)
        print("resume sent — streaming")

        t0 = time.time()
        try:
            while True:
                await asyncio.sleep(5)
                el = time.time() - t0
                b = f" battery={battery[0]}" if battery[0] else ""
                print(f"t={el:5.0f}s eeg_rows={counts['eeg']:8d} ppg={counts['ppg']:7d} acc={counts['acc']:7d} consumers={len(fan.clients)}{b}")
        except (KeyboardInterrupt, asyncio.CancelledError):
            pass
        finally:
            try:
                await client.write_gatt_char(CTRL, cmd("h"), response=False)
                print("halt sent (clean stop)")
            except Exception:
                pass
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(asyncio.run(main()))
    except KeyboardInterrupt:
        print("\nstopped")