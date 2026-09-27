"""Scan for ALL Polar H10s until we see one (B wakes when worn). Loops 60s."""
import asyncio

from bleak import BleakScanner


async def main():
    found = {}

    def cb(device, adv):
        if device.name and "H10" in device.name:
            found[device.address] = (device.name, adv.rssi)

    scanner = BleakScanner(detection_callback=cb)
    await scanner.start()
    for i in range(60):
        await asyncio.sleep(1)
        if found:
            await asyncio.sleep(3)  # let a couple more advertisements land
            break
    await scanner.stop()
    for addr, (name, rssi) in found.items():
        print(f"{name}  addr={addr}  rssi={rssi}")
    if not found:
        print("no H10 advertising in 60s")


asyncio.run(main())