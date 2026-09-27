"""H10 health check: read battery + body-sensor-location, wait for HR."""
import asyncio

from bleak import BleakScanner, BleakClient

HR = "00002a37-0000-1000-8000-00805f9b34fb"
BATT = "00002a19-0000-1000-8000-00805f9b34fb"
BSL = "00002a38-0000-1000-8000-00805f9b34fb"


async def main():
    dev = await BleakScanner.find_device_by_filter(
        lambda d, ad: ad and "Polar H10" in (d.name or ""), timeout=15)
    print("found:", dev.name)
    n = []
    async with BleakClient(dev) as client:
        try:
            batt = await client.read_gatt_char(BATT)
            print("battery:", batt[0], "%")
        except Exception as e:
            print("battery read failed:", e)
        try:
            bsl = await client.read_gatt_char(BSL)
            print("body sensor location:", list(bsl))
        except Exception as e:
            print("bsl read failed:", e)
        await client.start_notify(HR, lambda _, d: n.append(1))
        await asyncio.sleep(20)
        print(f"{len(n)} HR notifications in 20s")


asyncio.run(main())