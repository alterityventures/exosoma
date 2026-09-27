"""Query the H10's PMD for supported measurement settings (feature probe)."""
import asyncio
import sys

from bleak import BleakClient, BleakScanner

PMD_CP = "fb005c81-02e7-f387-1cad-8acd2d8df0c8"


async def main():
    want = sys.argv[1] if len(sys.argv) > 1 else None

    def match(d, ad):
        return bool(ad and d.name and "H10" in d.name and
                    (want is None or want in d.name))

    dev = await BleakScanner.find_device_by_filter(match, timeout=25)
    print("found:", dev.name)
    if not dev:
        sys.exit(1)

    async with BleakClient(dev) as client:
        q = asyncio.Queue()

        def on_cp(_c, data):
            q.put_nowait(bytes(data))

        await client.start_notify(PMD_CP, on_cp)

        # GET_MEASUREMENT_SETTINGS = 0x01, type ppi=3
        for name, ttype in (("ECG", 0), ("PPI", 3), ("ACC", 2)):
            await client.write_gatt_char(PMD_CP, bytes([0x01, ttype]),
                                         response=True)
            try:
                r = await asyncio.wait_for(q.get(), timeout=5)
                err = r[3] if len(r) > 3 else -1
                print(f"{name} (type {ttype}): resp={r.hex()} "
                    f"-> {'SUPPORTED' if err == 0 else f'err={err}'}")
            except asyncio.TimeoutError:
                print(f"{name}: no response")

        # also try GET_SDK_MODE_STATUS just to probe
        await client.write_gatt_char(PMD_CP, bytes([0x06]), response=True)
        try:
            r = await asyncio.wait_for(q.get(), timeout=5)
            print("SDK-mode status:", r.hex())
        except asyncio.TimeoutError:
            pass


asyncio.run(main())