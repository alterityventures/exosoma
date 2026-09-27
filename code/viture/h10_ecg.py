#!/usr/bin/env python3
"""Polar H10 ECG recorder via PMPP (PMD) service -> RR intervals by R-peak detect.

H10 does NOT support PMPP PPI (that's PPG sensors only). ECG IS supported
(130 Hz, 14-bit). We stream ECG, detect R-peaks, and derive RR intervals at
ECG resolution — better than the 1 Hz RR-broadcast packets anyway.

PMD protocol (from polar-ble-sdk sources):
  START: PMD_CP <- [0x02, 0x80|type, settings...]
         ECG settings: [0x00, 0x01, 0x82, 0x00]  (sampleRate=130 Hz LE16)
  DATA:  PMD_DATA notify: [type, ts:8 LE, frameType, samples...]
         ECG type-0 sample: 3 bytes LE signed int (microvolts)
  STOP:  PMD_CP <- [0x03, type]

Usage:
  python h10_ecg.py <seconds> <out_ecg.csv> [serial-substring] [--rr out_rr.csv]
"""

import asyncio
import csv
import sys
import time

from bleak import BleakClient, BleakScanner

PMD_CP = "fb005c81-02e7-f387-1cad-8acd2d8df0c8"
PMD_DATA = "fb005c82-02e7-f387-1cad-8acd2d8df0c8"

ECG_TYPE = 0x00
START = 0x02
STOP = 0x03
CP_RESPONSE = 0xF0


def detect_r_peaks(ecg, fs, min_dist_ms=250):
    """Simple adaptive R-peak detector: threshold on bandpassed signal."""
    import numpy as np
    n = len(ecg)
    if n < fs * 2:
        return []
    x = np.array(ecg, dtype=float)
    # crude highpass: subtract moving average (window ~ 0.2 s)
    w = max(int(fs * 0.2), 3)
    kernel = np.ones(w) / w
    base = np.convolve(x, kernel, mode="same")
    z = x - base
    # positive-going energy
    z = np.abs(z)
    # adaptive threshold: median + k * MAD
    med = np.median(z)
    mad = np.median(np.abs(z - med))
    thr = med + 8 * mad if mad > 0 else med * 3
    candidates = []
    i = 1
    while i < n:
        if z[i] > thr and z[i] >= z[i - 1] and z[i] >= z[i + 1 if i + 1 < n else i]:
            candidates.append(i)
        i += 1
    # enforce min distance
    min_dist = int(fs * min_dist_ms / 1000)
    peaks = []
    for c in candidates:
        if not peaks or c - peaks[-1] >= min_dist:
            peaks.append(c)
    return peaks


async def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seconds = float(args[0]) if args else 30.0
    out_ecg = args[1] if len(args) > 1 else "ecg.csv"
    want = args[2] if len(args) > 2 else None
    out_rr = None
    if "--rr" in sys.argv:
        out_rr = sys.argv[sys.argv.index("--rr") + 1]

    def match(d, ad):
        return bool(ad and d.name and "H10" in d.name and
                    (want is None or want in d.name))

    dev = await BleakScanner.find_device_by_filter(match, timeout=25)
    print("found:", dev.name if dev else None, flush=True)
    if not dev:
        sys.exit(1)

    samples = []  # (t_host, ts_device, uv)
    cp_q = asyncio.Queue()

    async with BleakClient(dev) as client:
        print("connected:", client.is_connected, flush=True)

        def on_cp(_c, data):
            cp_q.put_nowait(bytes(data))

        def on_data(_c, data):
            b = bytes(data)
            if not b or b[0] != ECG_TYPE or len(b) < 10:
                return
            if b[9] & 0x80:
                return  # compressed frame
            ts = int.from_bytes(b[1:9], "little")
            i = 10
            # 3-byte LE signed samples
            while i + 3 <= len(b):
                v = b[i] | (b[i + 1] << 8) | (b[i + 2] << 16)
                if v & 0x800000:
                    v -= 0x1000000
                samples.append((ts, v))
                i += 3

        await client.start_notify(PMD_CP, on_cp)
        await client.start_notify(PMD_DATA, on_data)

        start_pkt = bytes([START, ECG_TYPE, 0x00, 0x01, 0x82, 0x00, 0x01, 0x01, 0x0e, 0x00])
        print("start pkt:", start_pkt.hex(), flush=True)
        await client.write_gatt_char(PMD_CP, start_pkt, response=True)
        try:
            r = await asyncio.wait_for(cp_q.get(), timeout=5)
            ok = r[0] == CP_RESPONSE and len(r) > 3 and r[3] == 0
            print(f"CP: {r.hex()} -> {'STARTED' if ok else 'REFUSED'}",
                  flush=True)
            if not ok:
                sys.exit(2)
        except asyncio.TimeoutError:
            print("no CP response", flush=True)

        t0 = time.time()
        last = 0
        while time.time() - t0 < seconds:
            await asyncio.sleep(1.0)
            if len(samples) // 130 != last:
                el = time.time() - t0
                print(f"  t={el:5.1f}s samples={len(samples)} "
                      f"({len(samples)/max(el,0.1):.0f}/s)", flush=True)
                last = len(samples) // 130

        try:
            await client.write_gatt_char(PMD_CP, bytes([STOP, ECG_TYPE]),
                                         response=True)
        except Exception:
            pass

    if not samples:
        print("no ECG samples")
        sys.exit(3)

    with open(out_ecg, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ts_device", "uv"])
        for ts, v in samples:
            w.writerow([ts, v])
    print(f"{len(samples)} ECG samples -> {out_ecg}")

    if out_rr:
        fs = 130.0
        ecg = [v for _, v in samples]
        peaks = detect_r_peaks(ecg, fs)
        rrs = []
        for a, b in zip(peaks, peaks[1:]):
            rr_ms = (b - a) / fs * 1000
            if 300 <= rr_ms <= 2000:
                rrs.append(rr_ms)
        with open(out_rr, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["i", "rr_ms"])
            for i, rr in enumerate(rrs):
                w.writerow([i, f"{rr:.1f}"])
        if rrs:
            hr = 60000 / (sum(rrs) / len(rrs))
            import math
            diffs = [b - a for a, b in zip(rrs, rrs[1:])]
            rmssd = math.sqrt(sum(d * d for d in diffs) / len(diffs))
            print(f"{len(rrs)} RR intervals -> {out_rr}; "
                  f"HR {hr:.1f} bpm, RMSSD {rmssd:.1f} ms")
        else:
            print("no R-peaks detected")


asyncio.run(main())