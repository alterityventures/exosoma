#!/usr/bin/env python3
"""Scan for Polar H10 straps and print identity/address for dyad pinning.

Two H10s in one room both advertise "Polar H10 <NNNNNN>". To stream both in
one process (facilitator + client, the co-regulation dyad rig) you need a
stable per-device identifier for each:

  - macOS:  the bleak device address (a UUID, stable per strap)
  - Linux:  the public MAC address

Run this while both straps are worn/powered, note which address belongs to
whom (wear one strap at a time, or use the advertised name suffix), then
pin them in run_loop's dyad mode:

  ./.venv/bin/python tools/scan_h10s.py            # list, ~15s
  ./.venv/bin/python tools/scan_h10s.py --watch   # keep scanning, print live RSSI

Then start the dyad loop (run_loop.py --source h10-dyad) with the two
addresses; run_loop reads them from env H10_A / H10_B or --h10-a / --h10-b.
"""
from __future__ import annotations

import argparse
import asyncio
import sys

try:
    from bleak import BleakScanner
except Exception as e:
    print(f"bleak not available: {e}\n  install: ./.venv/bin/pip install bleak")
    raise SystemExit(1)


async def scan(duration: float):
    print(f"scanning {duration:.0f}s for Polar H10s (wear/power both straps)…")
    devices = await BleakScanner.discover(timeout=duration, return_adv=True)
    hits = []
    for d, adv in devices.values():
        name = d.name or ""
        if "Polar H10" in name or "Polar" in name:
            hits.append((d.address, name, adv.rssi))
    if not hits:
        print("no Polar devices found — check the strap is awake (wear it or")
        print("press the button; H10s sleep when unworn and unpaired).")
        return []
    print(f"\n{'ADDRESS':40}  {'RSSI':5}  NAME")
    for addr, name, rssi in sorted(hits, key=lambda h: -h[2]):
        print(f"{addr:40}  {rssi:>4}  {name}")
    if len(hits) >= 2:
        print("\nTwo H10s found. Pin them in run_loop dyad mode:")
        print("  H10_A='<addr1>' H10_B='<addr2>' "
              "./.venv/bin/python -m run_loop --source h10-dyad --sessions DIR --label \"…\"")
    return hits


async def watch():
    print("watching for Polar devices (Ctrl-C to stop)…")
    seen: dict[str, tuple[str, int]] = {}

    def cb(device, adv):
        name = device.name or ""
        if "Polar" in name and device.address not in seen:
            seen[device.address] = (name, adv.rssi)
            print(f"NEW  {device.address}  rssi={adv.rssi:>4}  {name}")

    scanner = BleakScanner(detection_callback=cb)
    await scanner.start()
    try:
        while True:
            await asyncio.sleep(1)
    except asyncio.CancelledError:
        pass
    finally:
        await scanner.stop()


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--watch", action="store_true", help="keep scanning until Ctrl-C")
    p.add_argument("--duration", type=float, default=15.0, help="scan seconds")
    args = p.parse_args()
    if args.watch:
        try:
            asyncio.run(watch())
        except KeyboardInterrupt:
            pass
    else:
        asyncio.run(scan(args.duration))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())