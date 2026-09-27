"""List all services/characteristics the H10 exposes."""
import asyncio

from bleak import BleakClient, BleakScanner


async def main():
    dev = await BleakScanner.find_device_by_filter(
        lambda d, ad: ad and "H10" in (d.name or ""), timeout=20)
    print("device:", dev.name)
    async with BleakClient(dev) as client:
        for s in client.services:
            for c in s.characteristics:
                print(f"svc={s.uuid[:8]} char={c.uuid} props={c.properties}")


asyncio.run(main())