"""List every service/characteristic a pinned H10 exposes pre-app, read the
body-sensor-location char, and probe a 2a37 notify round with a longer window."""
import asyncio
import sys

from bleak import BleakScanner, BleakClient

ADDR = sys.argv[1]
HR = "00002a37-0000-1000-8000-00805f9b34fb"
LOC = "00002a38-0000-1000-8000-00805f9b34fb"


async def main():
    dev = await BleakScanner.find_device_by_address(ADDR, timeout=10)
    if not dev:
        print("not advertising")
        return
    async with BleakClient(dev) as client:
        loc = await client.read_gatt_char(LOC)
        print("body sensor location:", list(loc))
        print("--- all services ---")
        for s in client.services:
            print(f"svc {s.uuid}")
            for c in s.characteristics:
                print(f"   {c.uuid} {c.properties}")
        print("--- 30s HR notify probe ---")
        beats = []

        def on_notify(_, data):
            beats.append(data.hex())

        await client.start_notify(HR, on_notify)
        for i in range(6):
            await asyncio.sleep(5)
            print(f"  t={5*(i+1)}s: {len(beats)} notifications")
        if beats:
            print("sample raw:", beats[:4])


asyncio.run(main())