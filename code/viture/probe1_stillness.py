#!/usr/bin/env python3
"""Probe 1: physiology in the VITURE Pro 2 IMU, cross-checked against the Polar H10.

Records simultaneously:
  - VITURE pose @ up to 240 Hz  (roll, pitch, yaw, quat)  -> poses.csv
  - Polar H10 RR intervals via BLE (0x2a37)              -> rr.csv
Both stamped with the same host monotonic-ish epoch (time.time()).

Then analyzes: breath bob (~0.1-0.5 Hz) and heartbeat/BCG (~0.8-2.0 Hz) in the
pitch/roll/yaw rate signals; if BCG is present, compares its peak frequency to
the H10's mean HR frequency.

Usage:
  python probe1_stillness.py record <seconds> <outdir>
  python probe1_stillness.py analyze <outdir>
  python probe1_stillness.py <seconds> <outdir>     # record then analyze
"""

import csv
import ctypes
import json
import sys
import time
from pathlib import Path

SDK_DIR = Path(__file__).resolve().parent / "sdk" / "macos"
LIB = SDK_DIR / "aarch64" / "libglasses.dylib"
PID = 0x1301

VITURE_IMU_MODE_POSE = 1
FREQ_HIGH = 4  # 500 Hz
FREQ_MEDIUM_HIGH = 3  # 240 Hz
FREQ_MEDIUM = 2  # 120 Hz
FREQ_LOW = 0  # 60 Hz


# ---------------------------------------------------------------- VITURE side
class ViturePose:
    """ctypes wrapper around libglasses (see viture_pose_sdk.py for details)."""

    def __init__(self):
        self.lib = ctypes.CDLL(str(LIB))
        lib = self.lib
        lib.xr_device_provider_set_log_level(0)
        lib.xr_device_provider_create.restype = ctypes.c_void_p
        lib.xr_device_provider_create.argtypes = [ctypes.c_int]
        lib.xr_device_provider_initialize.argtypes = [ctypes.c_void_p,
                                                      ctypes.c_char_p,
                                                      ctypes.c_char_p]
        lib.xr_device_provider_start.argtypes = [ctypes.c_void_p]
        lib.xr_device_provider_stop.argtypes = [ctypes.c_void_p]
        lib.xr_device_provider_shutdown.argtypes = [ctypes.c_void_p]
        lib.xr_device_provider_destroy.argtypes = [ctypes.c_void_p]
        lib.xr_device_provider_get_device_type.argtypes = [ctypes.c_void_p]
        lib.xr_device_provider_is_product_support_imu_frequency.argtypes = [
            ctypes.c_int, ctypes.c_int, ctypes.c_int]
        lib.xr_device_provider_register_imu_pose_callback.argtypes = [
            ctypes.c_void_p, ctypes.c_void_p]
        lib.xr_device_provider_open_imu.argtypes = [ctypes.c_void_p,
                                                    ctypes.c_uint8, ctypes.c_uint8]
        lib.xr_device_provider_close_imu.argtypes = [ctypes.c_void_p, ctypes.c_uint8]

        self.samples = []
        self._cb = ctypes.CFUNCTYPE(
            None, ctypes.POINTER(ctypes.c_float), ctypes.c_uint64)(self._on_pose)

    def _on_pose(self, data, ts):
        self.samples.append((time.time(), ts, list(data[:7])))

    def start(self):
        lib = self.lib
        self.handle = lib.xr_device_provider_create(PID)
        if not self.handle:
            raise RuntimeError("VITURE create failed")
        rc = lib.xr_device_provider_initialize(self.handle, None, None)
        if rc != 0:
            raise RuntimeError(f"initialize rc={rc}")
        rc = lib.xr_device_provider_start(self.handle)
        if rc != 0:
            raise RuntimeError(f"start rc={rc}")
        freq = FREQ_MEDIUM_HIGH
        while (freq > FREQ_LOW and
               not lib.xr_device_provider_is_product_support_imu_frequency(
                   PID, VITURE_IMU_MODE_POSE, freq)):
            freq -= 1
        lib.xr_device_provider_register_imu_pose_callback(self.handle, self._cb)
        rc = lib.xr_device_provider_open_imu(self.handle, VITURE_IMU_MODE_POSE, freq)
        if rc != 0:
            raise RuntimeError(f"open_imu rc={rc}")
        self.freq = freq
        return freq

    def stop(self):
        lib = self.lib
        try:
            lib.xr_device_provider_close_imu(self.handle, VITURE_IMU_MODE_POSE)
            lib.xr_device_provider_stop(self.handle)
            lib.xr_device_provider_shutdown(self.handle)
            lib.xr_device_provider_destroy(ctypes.c_void_p(self.handle))
        except Exception:
            pass


# ------------------------------------------------------------------- H10 side
def record_h10(stop_flag, rr_out, ecg_out):
    """Subscribe to the H10 via bleak using PMPP ECG (RR comes from R-peaks).

    The H10 does NOT support PMPP PPI (PPG-sensor feature) and this strap
    broadcasts 0x2a37 without the RR flag — so we stream ECG at 130 Hz and
    derive RR intervals by R-peak detection. Settings TLV from the device's
    own GET_MEASUREMENT_SETTINGS response: sampleRate=130 (0x82),
    resolution=14 bits. IMPORTANT: request byte is plain type (0x00), NOT
    0x80|type — the online bit makes the H10 reject the start.
    """
    import asyncio

    async def run():
        from bleak import BleakClient, BleakScanner
        device = await BleakScanner.find_device_by_filter(
            lambda d, ad: ad and "H10" in (d.name or ""), timeout=20)
        if device is None:
            print("H10 NOT FOUND", flush=True)
            return
        print(f"H10 found: {device.name}", flush=True)

        PMD_CP = "fb005c81-02e7-f387-1cad-8acd2d8df0c8"
        PMD_DATA = "fb005c82-02e7-f387-1cad-8acd2d8df0c8"
        cp_q = asyncio.Queue()

        def on_cp(_c, data):
            cp_q.put_nowait(bytes(data))

        def on_data(_c, data):
            b = bytes(data)
            if not b or b[0] != 0x00 or len(b) < 10 or (b[9] & 0x80):
                return
            ts = int.from_bytes(b[1:9], "little")
            i = 10
            while i + 3 <= len(b):
                v = b[i] | (b[i + 1] << 8) | (b[i + 2] << 16)
                if v & 0x800000:
                    v -= 0x1000000
                ecg_out.append((time.time(), ts, v))
                i += 3

        async with BleakClient(device) as client:
            await client.start_notify(PMD_CP, on_cp)
            await client.start_notify(PMD_DATA, on_data)
            start_pkt = bytes([0x02, 0x00, 0x00, 0x01, 0x82, 0x00,
                               0x01, 0x01, 0x0e, 0x00])
            await client.write_gatt_char(PMD_CP, start_pkt, response=True)
            try:
                r = await asyncio.wait_for(cp_q.get(), timeout=5)
                print(f"H10 ECG stream: {'STARTED' if r[3] == 0 else 'REFUSED ' + r.hex()}", flush=True)
            except asyncio.TimeoutError:
                print("H10 CP no response", flush=True)
            while not stop_flag.is_set():
                await asyncio.sleep(0.5)
            try:
                await client.write_gatt_char(PMD_CP, bytes([0x03, 0x00]),
                                             response=True)
            except Exception:
                pass

    try:
        asyncio.run(run())
    except Exception as e:
        print(f"H10 thread error: {e}", flush=True)


# -------------------------------------------------------------------- record
def record(seconds, outdir):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    import threading

    pose = ViturePose()
    rr_out = []
    ecg_out = []
    stop_flag = threading.Event()

    h10_thread = threading.Thread(
        target=record_h10, args=(stop_flag, rr_out, ecg_out), daemon=True)
    h10_thread.start()

    freq = pose.start()
    print(f"VITURE pose streaming at freq setting {freq} "
          f"(3=240Hz); recording {seconds}s ...", flush=True)

    t0 = time.time()
    try:
        while time.time() - t0 < seconds:
            time.sleep(0.5)
            el = time.time() - t0
            n_pose = len(pose.samples)
            if int(el) % 30 < 1:
                print(f"  t={el:6.0f}s pose={n_pose} ecg={len(ecg_out)}",
                      flush=True)
    except KeyboardInterrupt:
        print("interrupted", flush=True)

    pose.stop()
    stop_flag.set()
    time.sleep(2.0)  # let the H10 thread wind down

    pose_csv = outdir / "poses.csv"
    with open(pose_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t_host", "ts_device", "roll", "pitch", "yaw",
                    "qw", "qx", "qy", "qz"])
        for t, ts, d in pose.samples:
            w.writerow([f"{t:.4f}", ts] + [f"{x:.5f}" for x in d])

    ecg_csv = outdir / "ecg.csv"
    with open(ecg_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t_host", "ts_device", "uv"])
        for t, ts, v in ecg_out:
            w.writerow([f"{t:.4f}", ts, v])

    print(f"pose samples: {len(pose.samples)} -> {pose_csv}")
    print(f"ecg samples: {len(ecg_out)} -> {ecg_csv}")


# -------------------------------------------------------------------- analyze
def analyze(outdir):
    import math

    import numpy as np
    from scipy.signal import welch

    outdir = Path(outdir)
    poses = np.genfromtxt(outdir / "poses.csv", delimiter=",", names=True)
    ecg = np.genfromtxt(outdir / "ecg.csv", delimiter=",", names=True)

    dur = poses["t_host"][-1] - poses["t_host"][0]
    print(f"pose: {len(poses)} samples, {dur:.1f}s")
    print(f"ecg:  {len(ecg)} samples, {ecg['t_host'][-1] - ecg['t_host'][0]:.1f}s")

    # ---- H10 ground truth: R-peaks -> RR -> HR ----
    ecg_v = ecg["uv"]
    # Reconstruct per-sample host times: BLE frames share one t_host; the
    # device ts (ns) marks each frame's first sample. Within a frame, samples
    # are uniform at 130 Hz. Host-vs-device offset is stable (verified ±16ms).
    ts_dev = ecg["ts_device"] / 1e9
    t_host_raw = ecg["t_host"]
    b = np.nonzero(np.diff(ts_dev))[0]
    starts = np.concatenate([[0], b + 1])
    t_ecg = np.empty(len(ts_dev))
    for i, s in enumerate(starts):
        e = starts[i + 1] if i + 1 < len(starts) else len(ts_dev)
        t_ecg[s:e] = t_host_raw[s] + np.arange(e - s) / 130.0
    fs_ecg = 130.0
    # highpass ~0.5 Hz via moving-average subtraction
    w = max(int(fs_ecg * 2), 3)
    base = np.convolve(ecg_v, np.ones(w) / w, mode="same")
    z = np.abs(ecg_v - base)
    med, mad = np.median(z), np.median(np.abs(z - np.median(z)))
    thr = med + 8 * mad
    cand = [i for i in range(1, len(z) - 1)
            if z[i] > thr and z[i] >= z[i - 1] and z[i] >= z[i + 1]]
    min_dist = int(fs_ecg * 0.25)
    peaks = []
    for c in cand:
        if not peaks or c - peaks[-1] >= min_dist:
            peaks.append(c)
    rrs = [(b - a) / fs_ecg * 1000 for a, b in zip(peaks, peaks[1:])
           if 300 <= (b - a) / fs_ecg * 1000 <= 2000]
    hr_bpm = 60000.0 / (sum(rrs) / len(rrs))
    hr_hz = hr_bpm / 60.0
    diffs = [b - a for a, b in zip(rrs, rrs[1:])]
    rmssd = math.sqrt(sum(d * d for d in diffs) / len(diffs))
    print(f"\nH10 (from ECG R-peaks): {len(peaks)} beats, mean HR = {hr_bpm:.1f} bpm "
          f"({hr_hz:.3f} Hz), RMSSD = {rmssd:.1f} ms")

    # beat times in the POSE clock (both t_host = same epoch)
    beat_t = t_ecg[peaks]

    # ---- resample pose axes to uniform rate ----
    t = poses["t_host"] - poses["t_host"][0]
    fs = 1.0 / np.median(np.diff(t))
    print(f"pose rate: {fs:.1f} Hz")
    n = int(t[-1] * fs)
    ti = np.arange(n) / fs

    results = {}
    for axis in ("roll", "pitch", "yaw"):
        x = np.interp(ti, t, poses[axis])
        # remove slow drift (<0.05 Hz) so the spectrum shows oscillations
        x = x - np.convolve(x, np.ones(int(fs * 20)) / int(fs * 20),
                            mode="same") if fs * 20 < len(x) else x
        freqs, psd = welch(x, fs=fs, nperseg=int(fs * 30))
        # breath band 0.1-0.5 Hz
        breath_mask = (freqs >= 0.1) & (freqs <= 0.5)
        # pulse band 0.8-2.0 Hz
        pulse_mask = (freqs >= 0.8) & (freqs <= 2.0)
        breath_p = psd[breath_mask].max() if breath_mask.any() else 0
        pulse_p = psd[pulse_mask].max() if pulse_mask.any() else 0
        breath_f = freqs[breath_mask][psd[breath_mask].argmax()] if breath_mask.any() else 0
        pulse_f = freqs[pulse_mask][psd[pulse_mask].argmax()] if pulse_mask.any() else 0
        # total power as reference
        total = psd[1:].sum()
        results[axis] = dict(breath_f=float(breath_f), breath_p=float(breath_p),
                             pulse_f=float(pulse_f), pulse_p=float(pulse_p),
                             total=float(total))
        print(f"{axis:5s}: breath peak {breath_f:.3f} Hz "
              f"({breath_p / total * 100:.2f}% of power), "
              f"pulse peak {pulse_f:.3f} Hz ({pulse_p / total * 100:.2f}%)")

    # ---- BCG verdict: is there a pulse-band peak near the H10's HR? ----
    print("\n--- BCG check (IMU pulse peak vs H10 HR) ---")
    verdict = {}
    for axis, r in results.items():
        if r["pulse_p"] > 0:
            ratio = r["pulse_f"] / hr_hz
            match = 0.9 <= ratio <= 1.1
            verdict[axis] = dict(match=bool(match), ratio=float(ratio))
            print(f"{axis:5s}: IMU pulse {r['pulse_f']:.3f} Hz vs HR {hr_hz:.3f} Hz "
                  f"-> ratio {ratio:.2f} {'MATCH' if match else 'no match'}")
        else:
            verdict[axis] = dict(match=False, ratio=None)

    # ---- beat-locked average: does the IMU wiggle at the heartbeat? ----
    # (stronger evidence than the PSD peak: epoch the pitch-rate signal on
    #  each ECG R-peak and average)
    print("\n--- beat-locked average (pitch-axis, epoch at R-peak) ---")
    pre, post = 0.3, 0.6  # s around each beat
    segs = []
    for bt in beat_t:
        i0 = np.searchsorted(poses["t_host"], bt - pre)
        i1 = np.searchsorted(poses["t_host"], bt + post)
        if i1 - i0 > 10:
            seg = poses["pitch"][i0:i1]
            segs.append(seg[: len(seg) // 2 * 2].reshape(-1, 2).mean(axis=1))
    if segs:
        m = min(len(s) for s in segs)
        avg = np.mean([s[:m] for s in segs], axis=0)
        sd = np.std([s[:m] for s in segs], axis=0)
        sem = sd / math.sqrt(len(segs))
        swing = avg.max() - avg.min()
        noise = sem.max()
        snr = swing / noise if noise > 0 else 0
        print(f"n={len(segs)} beats; swing={swing:.4f} deg, max SEM={noise:.5f} "
              f"-> SNR={snr:.1f}")
        verdict["beat_locked_pitch"] = dict(
            n_beats=len(segs), swing_deg=float(swing),
            snr=float(snr), credible=bool(snr > 3))
    else:
        print("no segments")

    out = dict(hr_bpm=float(hr_bpm), rmssd_ms=float(rmssd),
               pose_hz=float(fs), axes=results, bcg=verdict)
    with open(outdir / "analysis.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nwritten: {outdir / 'analysis.json'}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else None
    if mode == "record":
        record(float(sys.argv[2]), sys.argv[3])
    elif mode == "analyze":
        analyze(sys.argv[2])
    elif mode and mode.replace(".", "").isdigit():
        record(float(mode), sys.argv[2] if len(sys.argv) > 2 else "probe1_out")
        analyze(sys.argv[2] if len(sys.argv) > 2 else "probe1_out")
    else:
        print(__doc__)
        sys.exit(1)