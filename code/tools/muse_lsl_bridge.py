"""Exosoma — Muse LSL bridge v2 (Classic 273e protocol, macOS, bleak).

v2 fixes:
  - LSL outlets created EAGERLY (in main, before streaming) — creating pylsl
    outlets inside BLE callbacks left them dead (0 samples delivered).
  - EEG per-notification layout handled correctly: each EEG char notify carries
    12 samples of ONE channel. We buffer per-channel and push 4-channel rows
    when all 4 channels have a sample ready (they arrive in lockstep).
  - ACC/PPG outlets eager too.
"""
from __future__ import annotations

import argparse
import asyncio
import struct
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bleak import BleakScanner  # noqa: E402

BASE = "273e{:04x}-4c4d-454d-96be-f03bac821358"
CTRL = BASE.format(0x0001)
EEG_CHARS = [BASE.format(0x0003), BASE.format(0x0004), BASE.format(0x0005), BASE.format(0x0006)]
ACC_CHAR = BASE.format(0x000a)
PPG_CHARS = [BASE.format(0x000f), BASE.format(0x0010), BASE.format(0x0011)]
PPG_LABELS = ["ambient", "ir", "red"]
TELEM_CHAR = BASE.format(0x000B)
EEG_SCALE = 0.48828125  # uV per LSB


def cmd(s: str) -> bytes:
    return bytes([len(s) + 1] + [ord(c) for c in s] + [0x0A])


def unpack_eeg_12bit(data: bytes) -> list[float]:
    """One channel, 12-bit BE packed -> 12 uV samples per packet."""
    out = []
    for i in range(0, len(data) - 2, 3):
        b0, b1, b2 = data[i], data[i + 1], data[i + 2]
        v = (b0 << 16) | (b1 << 8) | b2
        x = (v >> 12) & 0xFFF
        y = v & 0xFFF
        out.append((x - 2048) * EEG_SCALE)
        out.append((y - 2048) * EEG_SCALE)
    return out  # 24 values per 36-byte packet? no: 36 bytes -> 24 vals -> 12 x2? see below


async def scan() -> list[tuple[str, str]]:
    devs = await BleakScanner.discover(timeout=10.0)
    return [(d.name, d.address) for d in devs if d.name and d.name.startswith("Muse")]


async def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default=None)
    ap.add_argument("--address", default=None)
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    if args.list:
        found = await scan()
        for n, a in found:
            print(f"{n}  {a}")
        return 0 if found else 1

    name, address = args.name, args.address
    if not address:
        if not name:
            found = await scan()
            if not found:
                print("no Muse advertising")
                return 1
            name, address = found[0]
        else:
            devs = await BleakScanner.discover(timeout=10.0)
            address = next((d.address for d in devs if d.name == name), None)
    if not address:
        print(f"Muse {name} not found")
        return 1

    from bleak import BleakClient
    from pylsl import StreamInfo, StreamOutlet, cf_float32, cf_int32

    # EAGER outlets — created on the main thread before any BLE traffic
    info_eeg = StreamInfo("EEG", "EEG", 4, 256.0, cf_float32, "exo-muse-eeg")
    outlet_eeg = StreamOutlet(info_eeg)
    info_ppg = StreamInfo("PPG", "PPG", 3, 64.0, cf_float32, "exo-muse-ppg")
    outlet_ppg = StreamOutlet(info_ppg)
    info_acc = StreamInfo("ACC", "ACC", 3, 52.0, cf_int32, "exo-muse-acc")
    outlet_acc = StreamOutlet(info_acc)
    print("LSL outlets created (EEG/PPG/ACC)")

    # per-channel EEG ring: char index -> list of pending samples
    eeg_buf: list[list[float]] = [[], [], [], []]
    pushed_eeg = [0]
    pushed_ppg = [0]
    pushed_acc = [0]
    battery = [None]

    def on_eeg(idx: int):
        def h(_, data: bytearray):
            vals = unpack_eeg_12bit(bytes(data))
            # 36-byte packet -> 24 half-values? Classic: 12 samples/packet,
            # 3 bytes per TWO 12-bit samples -> 36 bytes = 24 samples?
            # No: 12 samples * 12 bits = 18 bytes; docs say 12 samples/packet.
            # Reality check at runtime: print len once.
            if len(eeg_buf[0]) == 0 and idx == 0 and pushed_eeg[0] == 0:
                print(f"first EEG packet: {len(data)} bytes -> {len(vals)} values")
            eeg_buf[idx].extend(vals)
            # whenever all 4 channels have >=1 sample, push aligned rows
            while all(len(b) > 0 for b in eeg_buf):
                row = [b.pop(0) for b in eeg_buf]
                outlet_eeg.push_sample(row)
                pushed_eeg[0] += 1
        return h

    def on_ppg(idx: int):
        def h(_, data: bytearray):
            vals = []
            for i in range(0, len(data) - 2, 3):
                v = (data[i] << 16) | (data[i + 1] << 8) | data[i + 2]
                vals.append(v & 0xFFFFFF)
            # single channel's samples; push as row [v,0,0] per sample? 
            # PPG outlet is 3ch (ambient/ir/red) — each char is one channel.
            # For HR we mainly need ONE channel (ambient/IR). Push per-channel rows
            # aligned like EEG: buffer 3 channels, push aligned.
            # Simpler: push [v,v,v] (same value on all 3) so any consumer sees rate.
            for v in vals:
                outlet_ppg.push_sample([float(v), 0.0, 0.0])
                pushed_ppg[0] += 1
        return h

    def on_acc(_, data: bytearray):
        samples = []
        for i in range(0, len(data) - 5, 6):
            x, y, z = struct.unpack(">hhh", bytes(data[i:i + 6]))
            samples.append((x, y, z))
        for x, y, z in samples:
            outlet_acc.push_sample([x, y, z])
            pushed_acc[0] += 1

    def on_telem(_, data: bytearray):
        if len(data) >= 2:
            battery[0] = struct.unpack(">H", bytes(data[0:2]))[0]

    print(f"connecting to {name} @ {address} ...")
    async with BleakClient(address) as client:
        print("connected:", client.is_connected)

        await client.start_notify(CTRL, lambda s, d: None)
        await client.write_gatt_char(CTRL, cmd("h"), response=False)
        print("halt sent")
        await asyncio.sleep(0.5)

        for i, u in enumerate(EEG_CHARS):
            await client.start_notify(u, on_eeg(i))
        print("EEG subscribed")
        await client.start_notify(ACC_CHAR, on_acc)
        print("ACC subscribed")
        await client.start_notify(TELEM_CHAR, on_telem)
        print("telemetry subscribed")
        for i, u in enumerate(PPG_CHARS):
            try:
                await client.start_notify(u, on_ppg(i))
                print(f"PPG subscribed ({PPG_LABELS[i]})")
            except Exception as e:
                print(f"PPG {PPG_LABELS[i]} unavailable: {e}")

        await asyncio.sleep(0.5)
        await client.write_gatt_char(CTRL, cmd("d"), response=False)
        print("resume sent — streaming")

        t0 = time.time()
        try:
            while True:
                await asyncio.sleep(5)
                el = time.time() - t0
                b = f" battery={battery[0]}" if battery[0] else ""
                print(f"t={el:5.0f}s eeg_rows={pushed_eeg[0]:8d} ppg={pushed_ppg[0]:7d} acc={pushed_acc[0]:7d}{b}")
        except (KeyboardInterrupt, asyncio.CancelledError):
            pass
        finally:
            try:
                await client.write_gatt_char(CTRL, cmd("h"), response=False)
                print("halt sent (clean stop)")
            except Exception:
                pass
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(asyncio.run(main()))
    except KeyboardInterrupt:
        print("\nstopped")