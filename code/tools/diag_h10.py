"""Raw BLE diagnostic for a pinned H10: find by address, connect, list HR
service characteristics, subscribe, dump 10s of notifications."""
import asyncio
import sys

from bleak import BleakScanner, BleakClient

ADDR = sys.argv[1] if len(sys.argv) > 1 else "3E944090-A2D8-AC6A-F9DB-74090B94D026"
HR = "00002a37-0000-1000-8000-00805f9b34fb"


async def main():
    dev = await BleakScanner.find_device_by_address(ADDR, timeout=10)
    print("found by address:", dev)
    if not dev:
        print("NOT ADVERTISING — strap asleep or off-body")
        return
    async with BleakClient(dev) as client:
        print("connected:", client.is_connected)
        svcs = client.services  # bleak 3.x: services discovered at connect
        for s in svcs:
            if "180d" in s.uuid.lower():
                print(f"HR service: {s.uuid}")
                for c in s.characteristics:
                    print("  char:", c.uuid, c.properties)
        beats = []

        def on_notify(_, data):
            flags = data[0]
            hr = data[1] if not (flags & 1) else int.from_bytes(data[1:3], "little")
            beats.append((hr, data.hex()))

        await client.start_notify(HR, on_notify)
        await asyncio.sleep(10)
        print(f"got {len(beats)} HR notifications in 10s")
        for b in beats[:6]:
            print("  hr:", b[0], "raw:", b[1])


asyncio.run(main())