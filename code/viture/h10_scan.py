"""Scan for ALL Polar H10 devices and dump name/address/RSSI for each."""
import asyncio

from bleak import BleakScanner


async def main():
    found = {}

    def cb(device, adv):
        if device.name and "H10" in device.name:
            found[device.address] = (device.name, adv.rssi)

    scanner = BleakScanner(detection_callback=cb)
    await scanner.start()
    await asyncio.sleep(12)
    await scanner.stop()
    for addr, (name, rssi) in found.items():
        print(f"{name}  addr={addr}  rssi={rssi}")
    if not found:
        print("no H10 advertising in 12s")


asyncio.run(main())