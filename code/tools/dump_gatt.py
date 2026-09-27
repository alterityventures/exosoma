#!/usr/bin/env python3
"""Dump GATT services of a BLE device (e.g. the Anko JLR-79408 / Anko43527533).

Usage:
  python3 dump_gatt.py                       # scan all BLE devices
  python3 dump_gatt.py NAME_PATTERN          # scan then connect & dump GATT
  python3 dump_gatt.py scan                  # scan only
  python3 dump_gatt.py --mac AA:BB:CC:DD:EE dumps services of a given address
"""
import asyncio
import sys

from bleak import BleakClient, BleakScanner
from bleak.backends.device import BLEDevice


def show_device(d: BLEDevice, rssi: int) -> str:
    name = d.name or "(unnamed)"
    return f"{name:32s} rssi={rssi:>5} addr={d.address}"


async def scan() -> list:
    print("Scanning for BLE devices (5s)...")
    # watch is idle/low-power; a few devices may need closer range
    devices = await BleakScanner.discover(timeout=5, return_adv=True)
    items = [(d, adv) for d, adv in devices.values()]
    # keep only the strongest adv for each device
    by_addr = {}
    for d, adv in items:
        cur = by_addr.get(d.address)
        if cur is None or (adv.rssi or 0) > (cur[1].rssi or 0):
            by_addr[d.address] = (d, adv)
    return [(d, adv) for d, adv in by_addr.values()]


def describe_uuid(uuid: str) -> str:
    u = uuid.lower()
    # known IDO / Realtek family handles this class of white-label watch
    known = {
        "0af0": "IDO/Realtek primary service (watch family)",
        "0af1": "IDO cmd write (chunked/health)",
        "0af2": "IDO health notify",
        "0af6": "IDO cmd write (normal)",
        "0af7": "IDO data notify",
        "ff00": "generic vendor service (command/response)",
        "ff01": "generic vendor response",
        "ff02": "generic vendor command",
        "1800": "Generic Access",
        "1801": "Generic Attribute",
        "180a": "Device Information",
        "180f": "Battery Service",
        "2a00": "Device Name",
        "2a19": "Battery Level",
        "2a29": "Manufacturer Name",
    }
    for prefix, desc in known.items():
        if u.startswith(prefix):
            return desc
    return ""


async def dump_gatt(device) -> None:
    print(f"\n=== Connecting to {device.name} {device.address} ===")
    try:
        async with BleakClient(device, timeout=15) as client:
            print(f"connected: {client.is_connected}")
            print(f"MTU: {client.mtu_size if hasattr(client,'mtu_size') else 'n/a'}")
            for service in client.services:
                desc = describe_uuid(service.uuid)
                print(f"\n[{service.uuid}] {desc}  ({service.handle})")
                for ch in service.characteristics:
                    props = ",".join(
                        p for p in ("read","write","write-without-response","notify","indicate")
                        if p in ch.properties
                    )
                    print(f"  CHAR {ch.uuid}  props={props}  handle=0x{ch.handle:04x}")
                    # try a read on readable chars (best-effort, no auth)
                    if "read" in ch.properties:
                        try:
                            val = await client.read_gatt_char(ch.uuid)
                            short = val.hex()[:40] if val else "(empty)"
                            print(f"    value={short}")
                        except Exception as e:
                            print(f"    read failed: {type(e).__name__}")
    except Exception as e:
        print(f"CONNECT/DUMP failed: {type(e).__name__}: {e}")


async def main() -> None:
    args = sys.argv[1:]
    if args and args[0] in ("scan", "--scan"):
        devices = await scan()
        for d, adv in sorted(devices, key=lambda pair: pair[1].rssi or 0, reverse=True):
            print(show_device(d, adv.rssi))
        return

    pattern = None
    mac = None
    if args and args[0].startswith("--mac"):
        mac = args[1]
    elif args:
        pattern = args[0]

    devices = await scan()
    if not devices:
        print("No BLE devices found. Ensure the watch is near, charged, screen on.")
        return

    for d, adv in sorted(devices, key=lambda pair: pair[1].rssi or 0, reverse=True):
        print(show_device(d, adv.rssi))

    target = None
    if mac:
        target = next((d for d, _ in devices if d.address.upper() == mac.upper()), None)
    elif pattern:
        target = next((d for d, _ in devices if pattern.lower() in (d.name or "").lower()), None)
        if not target:
            print(f"\nNo device named '{pattern}' found; picking strongest rssi as target.")
            target = devices[0][0]
    else:
        print("\nPicking strongest rssi as target for GATT dump.")
        target = devices[0][0]

    if target:
        await dump_gatt(target)


if __name__ == "__main__":
    asyncio.run(main())
