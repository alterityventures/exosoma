"""Quick scan: is the Muse advertising via BLE?

Usage: python tools/scan_muse.py
"""
import asyncio

from bleak import BleakScanner


async def main(timeout_s: float = 10.0) -> None:
    print(f"scanning {timeout_s}s for Muse...")
    devs = await BleakScanner.discover(timeout=timeout_s)
    muse = [d for d in devs if d.name and "muse" in d.name.lower()]
    for d in muse:
        rssi = getattr(d, "rssi", None) or (d.metadata or {}).get("rssi") if hasattr(d, "metadata") else None
        print(f"MUSE FOUND: {d.name}  addr={d.address}  rssi={rssi}")
    if not muse:
        print("no Muse advertising (wear it / press power button; Muse only advertises when on)")
    print(f"scan done, {len(devs)} devices total")


if __name__ == "__main__":
    asyncio.run(main())