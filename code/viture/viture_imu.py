#!/usr/bin/env python3
"""VITURE XR glasses IMU bridge — direct HID, no vendor SDK.

Protocol source: bfvogel/viture-webxr-extension VITURE_PROTOCOL.md
(reverse-engineered from mgschwan/viture_virtual_display).

Usage:
    viture_imu.py probe                 # enumerate VITURE HID interfaces
    viture_imu.py stream [seconds] [out.csv]
                                        # enable IMU, stream euler angles,
                                        # log t,raw0,raw1,raw2 to CSV

All VITURE glasses: USB VID 0x35CA. Two vendor HID interfaces:
  MCU  (commands, header 0xFF 0xFE)  |  IMU (data, header 0xFF 0xFC)
Reports are 64 bytes, usage page 0xFF00, report ID 0x00.
Euler floats at payload offset 18: raw0, raw1, raw2 — big-endian, byte-swapped.
"""

import struct
import sys
import time

import hid

VID = 0x35CA
IMU_HDR = b"\xff\xfc"
MCU_ACK_HDR = b"\xff\xfd"
REPORT_ID = 0x00

# ---------------------------------------------------------------- CRC-16-CCITT
def _crc16(data: bytes, start: int, length: int) -> int:
    crc = 0xFFFF
    for i in range(start, start + length):
        crc = ((crc << 8) ^ _CRC_TABLE[((crc >> 8) ^ data[i]) & 0xFF]) & 0xFFFF
    return crc


_CRC_TABLE = []
for _i in range(256):
    _crc = _i << 8
    for _ in range(8):
        _crc = ((_crc << 1) ^ 0x1021) if (_crc & 0x8000) else (_crc << 1)
    _CRC_TABLE.append(_crc & 0xFFFF)


def build_mcu_command(cmd_id: int, data: bytes, counter: int = 0) -> bytes:
    """Build an MCU command packet per VITURE_PROTOCOL.md."""
    packet_len = 18 + len(data) + 1
    pkt = bytearray(packet_len)
    pkt[0:2] = b"\xff\xfe"                      # MCU command header
    payload_len = 8 + 2 + 2 + len(data) + 1
    pkt[4:6] = struct.pack("<H", payload_len)   # payload length LE
    pkt[14:16] = struct.pack("<H", cmd_id)      # command id LE
    pkt[16:18] = struct.pack("<H", counter)     # message counter LE
    pkt[18 : 18 + len(data)] = data
    pkt[packet_len - 1] = 0x03                  # end marker
    crc = _crc16(pkt, 4, packet_len - 4)
    pkt[2:4] = struct.pack(">H", crc)          # CRC big-endian
    return bytes(pkt)


# ------------------------------------------------------------- float decoding
def _be_float_swapped(buf: bytes, off: int) -> float:
    """IMU floats are big-endian IEEE 754 stored byte-swapped."""
    return struct.unpack("<f", bytes(reversed(buf[off : off + 4])))[0]


def parse_imu(report: bytes):
    """Return (raw0, raw1, raw2) from an IMU packet, or None."""
    if len(report) < 30 or report[0:2] != IMU_HDR:
        return None
    return (
        _be_float_swapped(report, 18),
        _be_float_swapped(report, 22),
        _be_float_swapped(report, 26),
    )


# ---------------------------------------------------------------- device setup
def list_viture():
    """Enumerate all VITURE HID interfaces, grouped for display."""
    infos = hid.enumerate(VID)
    return infos


def open_interfaces():
    """Open every VITURE HID interface; return (opened, infos)."""
    opened = []
    infos = list_viture()
    for info in infos:
        try:
            dev = hid.device(path=info["path"])
            dev.open_path(info["path"])
            dev.set_nonblocking(True)
            opened.append((dev, info))
        except OSError as e:
            print(f"  ! could not open path={info['path']!r}: {e}")
    return opened, infos


def enable_imu(opened) -> int:
    """Send IMU-enable (0x15, 0x01) to every opened interface; count acks."""
    cmd = build_mcu_command(0x15, b"\x01")
    n_sent = 0
    for dev, info in opened:
        try:
            dev.write(bytes([REPORT_ID]) + cmd)
            n_sent += 1
        except OSError:
            pass  # IMU interface may reject commands — expected
    return n_sent


def probe():
    infos = list_viture()
    if not infos:
        print("No VITURE HID interfaces found (VID 0x%04X). Glasses not "
              "plugged in / not awake?" % VID)
        return 1
    print(f"{len(infos)} VITURE HID interface(s):")
    for i in infos:
        print(f"  path={i['path']!r}")
        print(f"    product_id=0x{i['product_id']:04X}  "
              f"interface={i.get('interface_number')}  "
              f"usage_page=0x{i.get('usage_page'):04X}  "
              f"usage=0x{i.get('usage'):04X}")
        print(f"    product={i.get('product_string')!r}  "
              f"manufacturer={i.get('manufacturer_string')!r}")
    return 0


def stream(seconds: float = 20.0, csv_path: str | None = None):
    opened, infos = open_interfaces()
    if not opened:
        print("No VITURE interface could be opened.")
        return 1
    print(f"opened {len(opened)} interface(s); sending IMU enable ...")
    enable_imu(opened)

    out = None
    if csv_path:
        out = open(csv_path, "w", buffering=1)
        out.write("t,raw0,raw1,raw2\n")

    t0 = time.time()
    n_imu = n_ack = 0
    last_print = 0.0
    print("streaming (Ctrl-C to stop) ...")
    try:
        while time.time() - t0 < seconds:
            got_any = False
            for dev, info in opened:
                report = dev.read(64, timeout_ms=10)
                while report:
                    got_any = True
                    if report[0:2] == IMU_HDR:
                        vals = parse_imu(report)
                        if vals:
                            n_imu += 1
                            t = time.time() - t0
                            if out:
                                out.write(f"{t:.4f},{vals[0]:.3f},"
                                          f"{vals[1]:.3f},{vals[2]:.3f}\n")
                            if t - last_print >= 0.5:
                                print(f"  t={t:6.2f}s  raw0={vals[0]:9.3f}  "
                                      f"raw1={vals[1]:9.3f}  "
                                      f"raw2={vals[2]:9.3f}")
                                last_print = t
                    elif report[0:2] == MCU_ACK_HDR:
                        n_ack += 1
                    report = dev.read(64, timeout_ms=0)
            if not got_any:
                time.sleep(0.002)
    except KeyboardInterrupt:
        print("\ninterrupted.")
    finally:
        if out:
            out.close()
        # best-effort disable
        for dev, info in opened:
            try:
                dev.write(bytes([REPORT_ID]) + build_mcu_command(0x15, b"\x00"))
            except OSError:
                pass
            dev.close()
    print(f"done: {n_imu} IMU packets, {n_ack} MCU acks, "
          f"{n_imu / max(seconds, 1e-9):.1f} Hz avg")
    if csv_path:
        print(f"log: {csv_path}")
    return 0


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "probe"
    if mode == "probe":
        sys.exit(probe())
    if mode == "stream":
        secs = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
        csv_path = sys.argv[3] if len(sys.argv) > 3 else None
        sys.exit(stream(secs, csv_path))
    print(__doc__)
    sys.exit(1)


if __name__ == "__main__":
    main()