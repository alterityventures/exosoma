#!/usr/bin/env python3
"""Probe the Anko (MOYOUNG-V2 / Da Fit NIO) watch to find the heart-rate
request command and confirm live HR (and optionally SpO2) come back.

Frame format (documented for MOYOUNG-V2):
  write to 0xfee2 (write-no-response):  fe ea 20 [len] [cmd] [data...]
  len = 5 + len(data); no payload -> fe ea 20 05 <cmd>
  responses notify on 0xfee3, framed fe ea, data like:
      5a 0a <hr>    heart rate BPM
      5a 0b <spo2>  blood oxygen %
      5a 20 <batt>  battery

Usage:
  probe_anko.py                    # scan, find Anko, probe HR commands
  probe_anko.py <seconds>          # keep listening N seconds after last cmd
  probe_anko.py --raw <addr>        # just stream all notify raw for N s
"""
import asyncio
import re
import struct
import sys
import time

from bleak import BleakClient, BleakScanner

FEE2_WRITE = "0000fee2-0000-1000-8000-00805f9b34fb"  # write-no-response cmd channel
HR_STD = "00002a37-0000-1000-8000-00805f9b34fb"
NOTIFY_CHARS = {
    "0000fee3-0000-1000-8000-00805f9b34fb": "fee3-respond",
    "0000fea1-0000-1000-8000-00805f9b34fb": "fea1",
    HR_STD: "HR(2a37)",
    "0000ae02-0000-1000-8000-00805f9b34fb": "ae02",
}

# MOYOUNG candidates: fe-ea framed "get record" cmds
HR_CMDS = [
    ("0x35 queryHR", bytes.fromhex("fe ea 20 05 35")),
    ("0x2f queryTimingHR", bytes.fromhex("fe ea 20 05 2f")),
]
# DaFitDesktop AB-header "get live value" cmds -> trigger single-shot measure
AB_CMDS = [
    ("AB get-heartrate", bytes.fromhex("ab 00 04 00 0a 00 ff")),
    ("AB get-bloodO2", bytes.fromhex("ab 00 04 00 0b 00 ff")),
    ("AB get-battery", bytes.fromhex("ab 00 04 00 04 00 ff")),
    ("AB get-deviceinfo", bytes.fromhex("ab 00 04 00 01 00 ff")),
]


def hexs(b):
    return b.hex(" ")


def decode_data(payload):
    """payload starts after the fe ea 20 len cmd prefix (or is the raw frame).
    Live measure responses per DaFitDesktop: FE EA 20 <subtype> <value>
        sub 0x05/0x06 = heart rate bpm, 0x07 = SpO2 %
    Legacy: 5A <cmd> <value>  with cmd 0x0A = HR, 0x0B = SpO2"""
    m = re.search(rb"\x5a(.)", payload, re.DOTALL)
    if m:
        tag = m.group(1)[0]
        body = payload[m.start() + 2:]
        if tag == 0x0A and len(body) >= 1:
            return f"HR5A={body[0]} bpm"
        if tag == 0x0B and len(body) >= 1:
            return f"SpO25A={body[0]}%"
        return f"5A {tag:02x}: {hexs(body)}"
    return None


async def find_anko(name="Anko"):
    for try_i in range(2):
        devs = await BleakScanner.discover(timeout=6 + try_i * 2)
        for d in devs:
            if d.name and name.lower() in d.name.lower():
                print(f"found {d.name} {d.address}")
                return d
    return None


async def probe(seconds=20):
    dev = await find_anko()
    if not dev:
        print("ERROR: Anko not found. Is it on and near?")
        return
    t0 = time.monotonic()

    async with BleakClient(dev, timeout=15) as client:
        print(f"connected: {client.is_connected}")

        # subscribe all notify channels
        async def handler(char_uuid):
            label = NOTIFY_CHARS.get(char_uuid, char_uuid[:8])

            async def cb(sender, data: bytearray):
                dt = time.monotonic() - t0
                b = bytes(data)
                dec = None
                if b.startswith(b"\xfe\xea") and len(b) >= 5:
                    # fe ea 20 <sub> <value>  : sub 05/06=HR, 07=SpO2 (DaFitDesktop)
                    sub, val = b[3], b[4]
                    if sub in (0x05, 0x06):
                        dec = f"HRlive={val} bpm (fe-ea sub={sub:02x})"
                    elif sub == 0x07:
                        dec = f"SpO2live={val}% (sub=07)"
                    else:
                        dec = decode_data(b[6:])
                if dec is None:
                    dec = decode_data(b[6:]) if b.startswith(b"\xfe\xea") else None
                if dec is None and char_uuid.lower() == HR_STD:
                    try:
                        fl = b[0]
                        off = 1
                        if fl & 0x01:
                            hr = struct.unpack_from("<H", b, off)[0]
                        else:
                            hr = b[off]
                        dec = f"HRstd={hr} bpm"
                    except Exception:
                        pass
                print(f"[{dt:6.2f}s] {label:14s} {hexs(b):40s} {dec or ''}")

            return cb

        print("Subscribing notify...")
        for svc in client.services:
            for ch in svc.characteristics:
                if ch.uuid in NOTIFY_CHARS and "notify" in ch.properties:
                    await client.start_notify(ch.uuid, await handler(ch.uuid))
                    print(f"  -> {ch.uuid} {NOTIFY_CHARS[ch.uuid]}")

        print("\nProbing HR command candidates...")
        for label, frame in HR_CMDS:
            print(f"  WRITE {label:24s} fe2 <- {hexs(frame)}")
            try:
                await client.write_gatt_char(FEE2_WRITE, frame, response=False)
            except Exception as e:
                print(f"    write failed: {type(e).__name__}: {e}")
            await asyncio.sleep(2.0)

        print("\nTrying AB-header live-measure commands...")
        for label, frame in AB_CMDS:
            print(f"  WRITE {label:26s} <- {hexs(frame)}")
            try:
                await client.write_gatt_char(FEE2_WRITE, frame, response=False)
            except Exception as e:
                print(f"    write failed: {type(e).__name__}: {e}")
            await asyncio.sleep(3.0)

        remaining = seconds
        print(f"\nListening {seconds}s...")
        while remaining > 0:
            await asyncio.sleep(min(1.0, remaining))
            remaining -= 1.0
        print("\nDone.")


if __name__ == "__main__":
    args = sys.argv[1:]
    secs = int(args[0]) if args and args[0].isdigit() else 20
    asyncio.run(probe(seconds=secs))
