#!/usr/bin/env python3
"""Live BLE stream reader for the Anko JLR-79408 / Anko43527533 watch.

Subscribes to every notify characteristic and:
  - decodes the standard BLE Heart Rate Measurement (0x2a37) incl. RR intervals
  - hex-dumps raw bytes from the Jieli vendor (feea), DA (190e) and app (ae00)
    channels so the health/HRV protocol can be reversed.

Usage:
  stream_anko.py           # scan, find 'Anko', stream ~20s
  stream_anko.py 60        # stream for 60 seconds
  stream_anko.py --mac AA.. # target a specific address
"""
import asyncio
import struct
import sys
import time

from bleak import BleakClient, BleakScanner


HR_MEASURE = "00002a37-0000-1000-8000-00805f9b34fb"
# candidate notify characteristics carrying health/sync/streaming data
NOTIFY_CHARS = {
    HR_MEASURE: "HR(2a37)",
    "0000fee3-0000-1000-8000-00805f9b34fb": "JL-vendor(fee3)",
    "0000ae02-0000-1000-8000-00805f9b34fb": "app-sync(ae02)",
    "00000003-0000-1000-8000-00805f9b34fb": "JL-DA(0003)",
    "0000fee1-0000-1000-8000-00805f9b34fb": "JL-fee1",
    "0000fea1-0000-1000-8000-00805f9b34fb": "JL-fea1",
}


def fmt_hex(b: bytes) -> str:
    return b.hex(" ")


def fmt_ascii(b: bytes) -> str:
    return "".join(chr(c) if 32 <= c < 127 else "." for c in b)


def parse_hr_measurement(data: bytes):
    """Decode the standard BLE Heart Rate Measurement value."""
    if not data:
        return "empty"
    flags = data[0]
    fmt = flags & 0x01          # 0 = uint8 bpm, 1 = uint16 bpm
    rr_present = bool(flags & 0x10)
    off = 1
    if fmt:
        hr = struct.unpack_from("<H", data, off)[0]
        off += 2
    else:
        hr = data[off]
        off += 1
    parts = [f"HR={hr} bpm"]
    if rr_present:
        rrs = []
        while off + 2 <= len(data):
            rr = struct.unpack_from("<H", data, off)[0]
            rrs.append(rr)          # 1024 = 1 second
            off += 2
        parts.append("RR=" + ",".join(str(round(r / 1024 * 1000)) for r in rrs) + "ms")
    return " | ".join(parts)


async def run(addr=None, seconds=20, name="Anko"):
    target = None
    if addr:
        target = {"address": addr.upper()}
    else:
        print(f"Scanning for '{name}' (5s)...")
        devs = await BleakScanner.discover(timeout=5)
        for d in devs:
            if d.name and name.lower() in d.name.lower():
                target = d
                print(f"  found {d.name} {d.address}")
                break
        if not target:
            print("  device not advertising; retrying a longer scan...")
            devs = await BleakScanner.discover(timeout=8)
            for d in devs:
                if d.name and name.lower() in d.name.lower():
                    target = d
                    print(f"  found {d.name} {d.address}")
                    break
    if not target:
        print("  ERROR: watch not found. Is it on and nearby?")
        return

    print(f"Connecting to {target['name'] if isinstance(target, dict) else target.name}...")
    async with BleakClient(target, timeout=15) as client:
        print(f"connected: {client.is_connected}")
        t0 = time.monotonic()

        # map notify handle -> human label on this device
        label_by_char = {}
        for service in client.services:
            for ch in service.characteristics:
                if ch.uuid in NOTIFY_CHARS:
                    label_by_char[ch.uuid.lower()] = NOTIFY_CHARS[ch.uuid]

        def make_handler(char_uuid):
            label = NOTIFY_CHARS.get(char_uuid, char_uuid[:8])

            async def handler(sender, data: bytearray):
                dt = time.monotonic() - t0
                if char_uuid.lower() == HR_MEASURE:
                    parsed = parse_hr_measurement(bytes(data))
                    print(f"[{dt:6.2f}s] {label:14s} {parsed}")
                else:
                    print(f"[{dt:6.2f}s] {label:14s} {fmt_hex(bytes(data))}  '{fmt_ascii(bytes(data))}'")

            return handler

        print("\nSubscribing to notify channels...")
        for service in client.services:
            for ch in service.characteristics:
                if ch.uuid in NOTIFY_CHARS and "notify" in ch.properties:
                    await client.start_notify(ch.uuid, make_handler(ch.uuid))
                    print(f"  sub {ch.uuid} {NOTIFY_CHARS[ch.uuid]}")
                elif ch.uuid in NOTIFY_CHARS:
                    print(f"  skip (no notify): {ch.uuid} {NOTIFY_CHARS[ch.uuid]}")

        print(f"\nStreaming for {seconds}s (Ctrl-C to stop)...")
        try:
            await asyncio.sleep(seconds)
        except KeyboardInterrupt:
            pass
        print("\nDone.")


if __name__ == "__main__":
    args = sys.argv[1:]
    secs = 20
    mac = None
    nm = "Anko"
    i = 0
    while i < len(args):
        if args[i] == "--mac" and i + 1 < len(args):
            mac = args[i + 1]
            i += 2
        elif args[i].isdigit():
            secs = int(args[i])
            i += 1
        else:
            nm = args[i]
            i += 1
    asyncio.run(run(addr=mac, seconds=secs, name=nm))
