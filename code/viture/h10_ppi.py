#!/usr/bin/env python3
"""Polar H10 PPI/RR recorder via Polar's PMPP (PMD) service — no Polar app needed.

Protocol from the official polar-ble-sdk sources (BlePmdClient.swift,
PmdControlPointCommand.swift, PpiData.swift):
  PMD_CP   (fb005c81): write [0x02, 0x80|type] to start online measurement
                       (0x03 = PPI; PPI takes no settings payload)
  PMD_DATA (fb005c82): notify frames:
      byte 0     = measurement type (3 = PPI)
      bytes 1-8  = timestamp (LE uint64)
      byte 9     = frame type (0 = raw type-0; 0x80 bit = compressed)
      bytes 10+  = PPI samples, 6 bytes each:
          [0]        hr (bpm)
          [1:3]      pp interval, LE uint16, ms   <- the RR interval
          [3:5]      pp error estimate, LE uint16, ms
          [5]        flags: bit0 blocker, bit1 skin contact,
                    bit2 skin contact supported
  CP responses arrive on PMD_CP as indicate: [0xF0, op, type, err, more?, params?]

Usage:
  python h10_ppi.py <seconds> <out.csv> [serial-substring]
"""

import asyncio
import csv
import sys
import time

from bleak import BleakClient, BleakScanner

PMD_CP = "fb005c81-02e7-f387-1cad-8acd2d8df0c8"
PMD_DATA = "fb005c82-02e7-f387-1cad-8acd2d8df0c8"

PPI_TYPE = 0x03
ONLINE_BIT = 0x80
START_MEASUREMENT = 0x02
STOP_MEASUREMENT = 0x03
CP_RESPONSE = 0xF0


async def main():
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 30.0
    out_csv = sys.argv[2] if len(sys.argv) > 2 else "ppi.csv"
    want = sys.argv[3] if len(sys.argv) > 3 else None

    def match(d, ad):
        return bool(ad and d.name and "H10" in d.name and
                    (want is None or want in d.name))

    dev = await BleakScanner.find_device_by_filter(match, timeout=25)
    print("found:", dev.name if dev else None, flush=True)
    if not dev:
        sys.exit(1)

    samples = []  # (t_host, hr, pp_ms, err_ms, flags)
    cp_response = asyncio.Queue()

    async with BleakClient(dev) as client:
        print("connected:", client.is_connected, flush=True)

        def on_cp(_c, data):
            b = bytes(data)
            cp_response.put_nowait(b)
            print(f"  CP response: {b.hex()}", flush=True)

        def on_data(_c, data):
            b = bytes(data)
            if not b or b[0] != PPI_TYPE or len(b) < 10:
                return
            frame_type = b[9]
            if frame_type & 0x80:
                print("  (compressed PPI frame — not parsed)", flush=True)
                return
            ts = int.from_bytes(b[1:9], "little")
            i = 10
            while i + 6 <= len(b):
                hr = b[i]
                pp = b[i + 1] | (b[i + 2] << 8)
                err = b[i + 3] | (b[i + 4] << 8)
                flags = b[i + 5]
                samples.append((time.time(), ts, hr, pp, err, flags))
                i += 6

        await client.start_notify(PMD_CP, on_cp)
        await client.start_notify(PMD_DATA, on_data)

        # start PPI online measurement: [0x02, 0x80|0x03], no settings
        await client.write_gatt_char(PMD_CP, bytes([START_MEASUREMENT,
                                                    ONLINE_BIT | PPI_TYPE]),
                                     response=True)
        try:
            resp = await asyncio.wait_for(cp_response.get(), timeout=5)
            if resp[0] == CP_RESPONSE and resp[3] == 0:
                print("PPI stream STARTED", flush=True)
            else:
                print(f"CP refused: {resp.hex()}", flush=True)
        except asyncio.TimeoutError:
            print("no CP response in 5s", flush=True)

        t0 = time.time()
        last = 0
        while time.time() - t0 < seconds:
            await asyncio.sleep(0.5)
            if samples and len(samples) != last:
                hr = samples[-1][2]
                pp = samples[-1][3]
                print(f"  t={time.time()-t0:5.1f}s n={len(samples)} "
                      f"hr={hr} pp={pp}ms", flush=True)
                last = len(samples)

        # stop
        try:
            await client.write_gatt_char(PMD_CP, bytes([STOP_MEASUREMENT,
                                                       PPI_TYPE]),
                                         response=True)
        except Exception:
            pass

    if samples:
        with open(out_csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["t_host", "ts_device", "hr", "pp_ms", "err_ms", "flags"])
            for t, ts, hr, pp, err, fl in samples:
                w.writerow([f"{t:.4f}", ts, hr, pp, err, fl])
        pps = [s[3] for s in samples]
        mean_hr = 60000 / (sum(pps) / len(pps))
        print(f"\n{len(samples)} PPI samples -> {out_csv}; "
              f"mean PP {sum(pps)/len(pps):.0f} ms -> {mean_hr:.1f} bpm")
    else:
        print("\nno PPI samples")


asyncio.run(main())