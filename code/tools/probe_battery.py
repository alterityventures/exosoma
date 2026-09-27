"""Read battery level (0x2a19) from both H10s + 30s HR probe each."""
import asyncio

from bleak import BleakScanner, BleakClient

ADDRS = {
    "A (20C7003A)": "3E944090-A2D8-AC6A-F9DB-74090B94D026",
    "B (20C71E3B)": "222CB02C-AB64-47E0-D69C-28F0C7972675",
}
HR = "00002a37-0000-1000-8000-00805f9b34fb"
BAT = "00002a19-0000-1000-8000-00805f9b34fb"


async def probe(label, addr):
    dev = await BleakScanner.find_device_by_address(addr, timeout=10)
    if not dev:
        print(f"{label}: not advertising")
        return
    async with BleakClient(dev) as client:
        bat = await client.read_gatt_char(BAT)
        print(f"{label}: battery = {bat[0]}%")
        beats = []

        def on_notify(_, data):
            beats.append(data.hex())

        await client.start_notify(HR, on_notify)
        await asyncio.sleep(15)
        print(f"{label}: {len(beats)} HR notifications in 15s")
        if beats:
            print(f"{label}: sample: {beats[:3]}")


async def main():
    for label, addr in ADDRS.items():
        try:
            await probe(label, addr)
        except Exception as e:
            print(f"{label}: ERROR {type(e).__name__}: {e}")


asyncio.run(main())