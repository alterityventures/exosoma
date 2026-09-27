#!/usr/bin/env python3
"""VITURE Pro 2 IMU pose bridge via the official libglasses SDK (ctypes).

Data: [roll, pitch, yaw, qw, qx, qy, qz] — NWU frame, degrees (SDK v2.4.0 Gen2 pose mode).

Usage:
    python viture_pose_sdk.py [seconds] [out.csv]

Requires the glasses plugged in. Gen2 pose needs glasses firmware >= the v2.4.0-era
update; if open_imu returns NOT_SUPPORTED, run the firmware update tool first.
"""

import csv
import ctypes
import sys
import time
from pathlib import Path

SDK_DIR = Path(__file__).resolve().parent / "sdk" / "macos"
LIB = SDK_DIR / "aarch64" / "libglasses.dylib"
VID = 0x35CA
PID = 0x1301  # VITURE Pro 2

# --- SDK constants (viture_protocol_public.h) ---
VITURE_IMU_MODE_RAW = 0
VITURE_IMU_MODE_POSE = 1
VITURE_IMU_FREQUENCY_LOW = 0          # 60 Hz
VITURE_IMU_FREQUENCY_MEDIUM_LOW = 1  # 90
VITURE_IMU_FREQUENCY_MEDIUM = 2      # 120
VITURE_IMU_FREQUENCY_MEDIUM_HIGH = 3  # 240
VITURE_IMU_FREQUENCY_HIGH = 4        # 500


def main():
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0
    csv_path = sys.argv[2] if len(sys.argv) > 2 else None

    lib = ctypes.CDLL(str(LIB))
    lib.xr_device_provider_set_log_level(3)  # debug

    # callback types
    POSE_CB = ctypes.CFUNCTYPE(None, ctypes.POINTER(ctypes.c_float), ctypes.c_uint64)
    RAW_CB = ctypes.CFUNCTYPE(None, ctypes.POINTER(ctypes.c_float),
                              ctypes.c_uint64, ctypes.c_uint64)

    lib.xr_device_provider_create.restype = ctypes.c_void_p
    lib.xr_device_provider_create.argtypes = [ctypes.c_int]
    lib.xr_device_provider_initialize.argtypes = [ctypes.c_void_p, ctypes.c_char_p,
                                                  ctypes.c_char_p]
    lib.xr_device_provider_get_device_type.restype = ctypes.c_int
    lib.xr_device_provider_get_device_type.argtypes = [ctypes.c_void_p]
    lib.xr_device_provider_get_glasses_version.argtypes = [ctypes.c_void_p,
                                                           ctypes.c_char_p,
                                                           ctypes.POINTER(ctypes.c_int)]
    lib.xr_device_provider_get_wear_status.argtypes = [ctypes.c_void_p,
                                                       ctypes.POINTER(ctypes.c_uint8)]
    lib.xr_device_provider_is_product_support_imu_frequency.argtypes = [
        ctypes.c_int, ctypes.c_int, ctypes.c_int]
    lib.xr_device_provider_open_imu.argtypes = [ctypes.c_void_p, ctypes.c_uint8,
                                                 ctypes.c_uint8]
    lib.xr_device_provider_close_imu.argtypes = [ctypes.c_void_p, ctypes.c_uint8]
    lib.xr_device_provider_register_imu_pose_callback.argtypes = [ctypes.c_void_p,
                                                                 ctypes.c_void_p]
    lib.xr_device_provider_register_imu_raw_callback.argtypes = [ctypes.c_void_p,
                                                                 ctypes.c_void_p]
    lib.xr_device_provider_start.argtypes = [ctypes.c_void_p]
    lib.xr_device_provider_stop.argtypes = [ctypes.c_void_p]
    lib.xr_device_provider_shutdown.argtypes = [ctypes.c_void_p]
    lib.xr_device_provider_destroy.argtypes = [ctypes.c_void_p]

    samples = []

    @POSE_CB
    def on_pose(data, ts):
        d = data[:7]
        samples.append((time.time(), ts, [f for f in d]))
        n = len(samples)
        if n <= 5 or n % 60 == 0:
            r, p, y = d[0], d[1], d[2]
            print(f"  #{n} ts={ts} roll={r:8.2f} pitch={p:8.2f} yaw={y:8.2f} "
                  f"q=({d[3]:.2f},{d[4]:.2f},{d[5]:.2f},{d[6]:.2f})")

    print(f"create(pid=0x{PID:04X}) ...")
    handle = lib.xr_device_provider_create(PID)
    if not handle:
        print("ERROR: create returned NULL (glasses not connected?)")
        return 1
    print("initialize ...")
    rc = lib.xr_device_provider_initialize(handle, None, None)
    print(f"  initialize rc={rc}")
    if rc != 0:
        return 1
    print("start ...")
    rc = lib.xr_device_provider_start(handle)
    print(f"  start rc={rc}")
    if rc != 0:
        return 1

    dt = lib.xr_device_provider_get_device_type(handle)
    print(f"  device type = {dt} (0=GEN1, 1=GEN2, 2=CARINA)")

    # firmware check
    buf = ctypes.create_string_buffer(256)
    blen = ctypes.c_int(256)
    rc = lib.xr_device_provider_get_glasses_version(handle, buf, ctypes.byref(blen))
    print(f"  firmware: rc={rc} version={buf.raw[:blen.value]!r}")

    ws_val = ctypes.c_uint8(0xFF)
    rc = lib.xr_device_provider_get_wear_status(handle, ctypes.byref(ws_val))
    print(f"  wear status: rc={rc} worn={ws_val.value}")

    # capability check (like the demo): highest supported POSE frequency
    imu_freq = VITURE_IMU_FREQUENCY_HIGH
    while (imu_freq > VITURE_IMU_FREQUENCY_LOW and
           not lib.xr_device_provider_is_product_support_imu_frequency(
               PID, VITURE_IMU_MODE_POSE, imu_freq)):
        imu_freq -= 1
    print(f"  pose freq supported: {imu_freq} (0=60,1=90,2=120,3=240,4=500)")

    # register pose callback then open IMU in POSE mode
    lib.xr_device_provider_register_imu_pose_callback(handle, on_pose)
    rc = lib.xr_device_provider_open_imu(handle, VITURE_IMU_MODE_POSE, imu_freq)
    print(f"  open_imu(POSE, freq={imu_freq}) rc={rc}")
    if rc != 0:
        print("POSE mode failed — trying RAW mode ...")
        @RAW_CB
        def on_raw(data, ts, vsync):
            d = data[:10]
            samples.append((time.time(), ts, [f for f in d]))
            if len(samples) % 60 == 0:
                print(f"  raw #{len(samples)} gyro=({d[0]:.1f},{d[1]:.1f},{d[2]:.1f}) "
                      f"acc=({d[3]:.2f},{d[4]:.2f},{d[5]:.2f})")
        lib.xr_device_provider_register_imu_raw_callback(handle, on_raw)
        rc = lib.xr_device_provider_open_imu(handle, VITURE_IMU_MODE_RAW,
                                             VITURE_IMU_FREQUENCY_MEDIUM)
        print(f"  open_imu(RAW, 120Hz) rc={rc}")

    if rc == 0:
        t0 = time.time()
        try:
            while time.time() - t0 < seconds:
                time.sleep(0.2)
        except KeyboardInterrupt:
            pass
        dur = time.time() - t0
        lib.xr_device_provider_close_imu(handle, VITURE_IMU_MODE_POSE)
        lib.xr_device_provider_close_imu(handle, VITURE_IMU_MODE_RAW)
        n = len(samples)
        print(f"\n{n} samples in {dur:.1f}s = {n / dur:.1f} Hz")
        if csv_path and n:
            with open(csv_path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["t_host", "ts_device", "roll", "pitch", "yaw",
                            "qw", "qx", "qy", "qz"])
                for t, ts, d in samples:
                    row = [f"{t:.4f}", ts] + [f"{x:.4f}" for x in d]
                    w.writerow(row)
            print(f"log: {csv_path}")
    else:
        print("\nNo IMU stream obtained.")

    lib.xr_device_provider_stop(handle)
    lib.xr_device_provider_shutdown(handle)
    lib.xr_device_provider_destroy(ctypes.c_void_p(handle))
    return 0


if __name__ == "__main__":
    sys.exit(main())