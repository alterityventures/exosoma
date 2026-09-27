"""Connect to the currently-advertising H10 (whichever one) and count beats."""
import asyncio
import sys

from bleak import BleakClient, BleakScanner

HR = "00002a37-0000-1000-8000-00805f9b34fb"
WANT = sys.argv[1] if len(sys.argv) > 1 else None  # optional serial substring e.g. 1E3B


async def main():
    def match(d, ad):
        if not (ad and d.name and "H10" in d.name):
            return False
        return WANT is None or WANT in d.name

    dev = await BleakScanner.find_device_by_filter(match, timeout=25)
    print("found:", dev.name if dev else None)
    if not dev:
        sys.exit(1)
    beats = []
    async with BleakClient(dev) as client:
        print("connected:", client.is_connected)

        def on_notify(_, data):
            b = bytes(data)
            flags = b[0]
            idx = 1 + (2 if flags & 0x01 else 1)
            rr = []
            if flags & 0x08:
                while idx + 1 < len(b):
                    raw = b[idx] | (b[idx + 1] << 8)
                    idx += 2
                    rr.append(raw / 1.024)
            beats.append(rr)
            if len(beats) <= 5:
                print(f"  beat: raw={b.hex()} rr_ms={[round(x, 1) for x in rr]}")

        await client.start_notify(HR, on_notify)
        await asyncio.sleep(20)
        n_rr = sum(len(x) for x in beats)
        print(f"{len(beats)} notifications, {n_rr} RR intervals in 20s")
        if n_rr > 0:
            all_rr = [x for xs in beats for x in xs]
            hr = 60000 / (sum(all_rr) / len(all_rr))
            print(f"mean HR ~ {hr:.1f} bpm  OK")


asyncio.run(main())