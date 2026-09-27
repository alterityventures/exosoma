"""Bypass test: subscribe directly via CCCD write on strap A, then — if still
silent — use Polar's own control point (svc fb005c80 char fb005c81) to send the
PMRA 'subscribe' op, which is how Polar apps start HR streaming pre-ECG.

Also tests: maybe the strap only streams AFTER first read of 2a37 CCCD or a
re-subscribe. Dump raw notification payloads if any arrive."""
import asyncio
import struct

from bleak import BleakScanner, BleakClient

ADDR = "3E944090-A2D8-AC6A-F9DB-74090B94D026"
HR = "00002a37-0000-1000-8000-00805f9b34fb"
PMRA_CTRL = "fb005c81-02e7-f387-1cad-8acd2d8df0c8"
PMRA_NOTIF = "fb005c82-02e7-f387-1cad-8acd2d8df0c8"


async def main():
    dev = await BleakScanner.find_device_by_address(ADDR, timeout=10)
    async with BleakClient(dev) as client:
        hr_beats = []
        pmra_msgs = []

        def on_hr(_, data):
            hr_beats.append(data.hex())

        def on_pmra(_, data):
            pmra_msgs.append(data.hex())

        # subscribe to BOTH: standard HR + Polar's PMRA notification channel
        await client.start_notify(HR, on_hr)
        await client.start_notify(PMRA_NOTIF, on_pmra)

        # Polar PMRA control op: 0x01 = get available features; the act of
        # writing also wakes the stream on some firmware.
        try:
            await client.write_gatt_char(PMRA_CTRL, struct.pack("<BB", 0x01, 0x00))
            print("PMRA get-features sent")
        except Exception as e:
            print("PMRA write failed:", e)

        for i in range(6):
            await asyncio.sleep(5)
            print(f"t={5*(i+1)}s: hr={len(hr_beats)} pmra={len(pmra_msgs)}")
        if pmra_msgs:
            print("pmra payloads:", pmra_msgs[:6])
        if hr_beats:
            print("hr payloads:", hr_beats[:6])


asyncio.run(main())