"""Long-window single-strap HR probe: connect, subscribe, report every 10s for
60s, catch disconnects. Tests wear/contact detection + notification flow."""
import asyncio
import sys

from bleak import BleakScanner, BleakClient

ADDR = sys.argv[1]
WINDOW = int(sys.argv[2]) if len(sys.argv) > 2 else 60
HR = "00002a37-0000-1000-8000-00805f9b34fb"


async def main():
    dev = await BleakScanner.find_device_by_address(ADDR, timeout=10)
    if not dev:
        print("not advertising — strap asleep/off-body")
        return
    print(f"found: {dev.name} rssi ok")
    async with BleakClient(dev) as client:
        print(f"connected: {client.is_connected}")
        beats = []
        last_err = None

        def on_hr(_, data):
            flags = data[0]
            hr = data[1] if not (flags & 1) else int.from_bytes(data[1:3], "little")
            rr_present = bool(flags & 0x10)
            beats.append((hr, rr_present, data.hex()))

        try:
            await client.start_notify(HR, on_hr)
        except Exception as e:
            print("start_notify failed:", e)
            return
        for i in range(WINDOW // 10):
            await asyncio.sleep(10)
            ok = client.is_connected
            print(f"t={10*(i+1)}s: connected={ok} hr_notifications={len(beats)}")
            if not ok:
                print("  (disconnected mid-window)")
                break
        if beats:
            print(f"\nFIRST HR PAYLOADS ({len(beats)} total):")
            for b in beats[:8]:
                print(f"  hr={b[0]} rr_present={b[1]} raw={b[2]}")
            hrs = [b[0] for b in beats]
            print(f"hr range: {min(hrs)}-{max(hrs)} bpm")
        else:
            print("\nNO HR DATA — strap not streaming. Wear-detection failing or sensor fault.")


asyncio.run(main())