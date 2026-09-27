"""Quick H10 notification dump: 12s of raw 0x2a37 packets, decode flags."""
import asyncio

from bleak import BleakScanner, BleakClient

HR = "00002a37-0000-1000-8000-00805f9b34fb"


async def main():
    dev = await BleakScanner.find_device_by_filter(
        lambda d, ad: ad and "Polar H10" in (d.name or ""), timeout=15)
    print("found:", dev.name, dev.address)
    beats = []

    async with BleakClient(dev) as client:
        print("connected:", client.is_connected)

        def on_notify(_, data):
            beats.append(bytes(data))
            if len(beats) <= 3:
                print("  raw:", bytes(data).hex())

        await client.start_notify(HR, on_notify)
        await asyncio.sleep(12)
        print(f"{len(beats)} notifications in 12s")
        if beats:
            flags = beats[0][0]
            print(f"first flags byte: 0x{flags:02x} "
                  f"-> RR-present bit (0x08): {bool(flags & 0x08)}")


asyncio.run(main())