#!/usr/bin/env python3
"""Try MOYOUNG real-time-heart-rate trigger candidates against the watch.

The watch is MOYOUNG-V2 (Da Fit NIO): command-response, writes on 0xfee2
(fe ea 20 <len> <type> [payload]), responses notify on 0xfee3. We already
confirmed 0x2f and 0x35 get framed responses. The unknown is the command
the watch expects to START a live single-shot HR measurement (result comes
back on the same channel with type=CMD_TRIGGER_MEASURE_HEARTRATE, payload[0]=BPM).

We trial a spread of plausible trigger types + payloads and decode anything
that comes back.
"""
import asyncio
import re
import time
from bleak import BleakClient, BleakScanner

FEE2 = "0000fee2-0000-1000-8000-00805f9b34fb"
NOTIFY = {
    "0000fee3-0000-1000-8000-00805f9b34fb": "fee3",
    "00002a37-0000-1000-8000-00805f9b34fb": "HRstd",
    "0000ae02-0000-1000-8000-00805f9b34fb": "ae02",
    "0000fee1-0000-1000-8000-00805f9b34fb": "fee1",
}

# candidate trigger types (fe ea 20 06 <type> 00 = start-measure per Gadgetbridge)
CANDIDATES = [
    ("0x2f START",           bytes.fromhex("fe ea 20 06 2f 00")),  # CMD_TRIGGER_MEASURE_HEARTRATE start
    ("0x2f STOP",            bytes.fromhex("fe ea 20 06 2f ff")),
    ("0x0a START",           bytes.fromhex("fe ea 20 06 0a 00")),  # DaFitDesktop HR tag 0x0A
    ("0x0a STOP",            bytes.fromhex("fe ea 20 06 0a ff")),
    ("0x35 START",           bytes.fromhex("fe ea 20 06 35 00")),
    ("0x06 00",              bytes.fromhex("fe ea 20 06 06 00")),
    ("0x1a 00 00",           bytes.fromhex("fe ea 20 07 1a 00 00")),
    ("0x25 00",              bytes.fromhex("fe ea 20 06 25 00")),
    ("AB 2F",                bytes.fromhex("ab 00 04 00 2f 00 ff")),
    ("AB 0A",                bytes.fromhex("ab 00 04 00 0a 00 ff")),
]


def hexs(b):
    return b.hex(" ")


def classify(b):
    # fe ea 20 <len> <type> <payload>
    if b.startswith(b"\xfe\xea") and len(b) >= 5:
        t = b[4]
        payload = b[5:]
        nice = {
            0x2f: "RESP/timingHR", 0x35: "RESP/hrQuery", 0x64: "keepalive",
            0x0a: "HRvalue?", 0x15: "?", 0x16: "?", 0x03: "?",
        }.get(t, f"type={t:02x}")
        return f"fe-ea {nice} payload={hexs(payload) or '(none)'}"
    if b.startswith(b"\x5a"):
        return f"5A-pkt {hexs(b)}"
    return hexs(b)


async def find_anko(name="Anko"):
    for i in range(2):
        devs = await BleakScanner.discover(timeout=6 + i * 3)
        for d in devs:
            if d.name and name.lower() in d.name.lower():
                print(f"found {d.name} {d.address}")
                return d
    return None


async def run(secs=25):
    dev = await find_anko()
    if not dev:
        print("ERROR: Anko not found")
        return
    t0 = time.monotonic()

    async with BleakClient(dev, timeout=15) as client:
        print(f"connected: {client.is_connected}")

        async def cb(sender, data: bytearray):
            dt = time.monotonic() - t0
            b = bytes(data)
            label = NOTIFY.get(sender.uuid.lower(), sender.uuid[:8]) if hasattr(sender, "uuid") else str(sender)[:8]
            print(f"[{dt:6.2f}s] {label:8s} {classify(b)}")

        for svc in client.services:
            for ch in svc.characteristics:
                if ch.uuid in NOTIFY and "notify" in ch.properties:
                    await client.start_notify(ch.uuid, cb)
                    print(f"  sub {NOTIFY[ch.uuid]}")

        print(f"\nProbing {len(CANDIDATES)} trigger candidates...")
        for label, fr in CANDIDATES:
            dt = time.monotonic() - t0
            print(f"[{dt:5.2f}s] TX {label:12s} <- {hexs(fr)}")
            try:
                await client.write_gatt_char(FEE2, fr, response=False)
            except Exception as e:
                print(f"      write err {type(e).__name__}: {e}")
            await asyncio.sleep(1.6)

        print(f"\nListening {secs}s...")
        await asyncio.sleep(secs)
        print("Done.")


if __name__ == "__main__":
    import sys
    s = int(sys.argv[1]) if len(sys.argv) > 1 else 25
    asyncio.run(run(s))
