#!/usr/bin/env python3
"""Try IMU-enable command variants against the Pro 2's single HID interface."""
import struct
import sys
import time

import hid

VID = 0x35CA

CRC_TABLE = []
for _i in range(256):
    _crc = _i << 8
    for _ in range(8):
        _crc = ((_crc << 1) ^ 0x1021) if (_crc & 0x8000) else (_crc << 1)
    CRC_TABLE.append(_crc & 0xFFFF)


def crc16(data: bytes, start: int, length: int) -> int:
    crc = 0xFFFF
    for i in range(start, start + length):
        crc = ((crc << 8) ^ CRC_TABLE[((crc >> 8) ^ data[i]) & 0xFF]) & 0xFFFF
    return crc


def cmd_c_style(cmd_id: int, data: bytes) -> bytes:
    """Official-SDK style: 64-byte report, no end marker, CRC over 4..(16+2+len)."""
    pkt = bytearray(64)
    pkt[0:2] = b"\xff\xfe"
    payload_len = 0x0C + len(data)  # 8 zeros + cmd(2) + counter(2) [+ data]
    pkt[4:6] = struct.pack("<H", payload_len)
    pkt[14:16] = struct.pack("<H", cmd_id)
    pkt[16:18] = b"\x00\x00"  # counter 0 (SDK style)
    pkt[18 : 18 + len(data)] = data
    crc = crc16(pkt, 4, payload_len + 2)
    pkt[2:4] = struct.pack(">H", crc)
    return bytes(pkt)


def cmd_js_style(cmd_id: int, data: bytes, counter: int = 1) -> bytes:
    """WebHID-extension style: short packet, end marker 0x03, CRC includes it."""
    n = 18 + len(data) + 1
    pkt = bytearray(n)
    pkt[0:2] = b"\xff\xfe"
    plen = 8 + 2 + 2 + len(data) + 1
    pkt[4:6] = struct.pack("<H", plen)
    pkt[14:16] = struct.pack("<H", cmd_id)
    pkt[16:18] = struct.pack("<H", counter)
    pkt[18 : 18 + len(data)] = data
    pkt[n - 1] = 0x03
    crc = crc16(pkt, 4, n - 4)
    pkt[2:4] = struct.pack(">H", crc)
    return bytes(pkt)


def main():
    infos = hid.enumerate(VID)
    print(f"{len(infos)} VITURE HID interface(s)")
    for i in infos:
        print(f"  PID 0x{i['product_id']:04X} if={i.get('interface_number')} "
              f"usage_page=0x{i.get('usage_page'):04X} usage=0x{i.get('usage'):04X} "
              f"product={i.get('product_string')!r}")
    if not infos:
        return 1

    dev = hid.device()
    dev.open_path(infos[0]["path"])
    dev.set_nonblocking(True)
    print("interface opened")

    variants = [
        ("C-style 64B enable", bytes([0x00]) + cmd_c_style(0x15, b"\x01")),
        ("JS-style 20B enable", bytes([0x00]) + cmd_js_style(0x15, b"\x01")),
        ("JS no-report-id", cmd_js_style(0x15, b"\x01")),
        ("simple FF FE 15 01", bytes([0x00, 0xFF, 0xFE, 0x15, 0x01])),
        ("simple 15 01", bytes([0x00, 0x15, 0x01])),
    ]

    for name, buf in variants:
        n = dev.write(buf)
        print(f"sent {name}: write returned {n}")
        # listen 1.5 s
        t0 = time.time()
        rx = 0
        while time.time() - t0 < 1.5:
            r = dev.read(64, timeout_ms=50)
            if r:
                rx += 1
                print(f"   RX[{rx}] {' '.join(f'{b:02x}' for b in r[:32])}")
        print(f"   -> {rx} packet(s) in 1.5 s")
        if rx:
            print("WORKING VARIANT:", name)
            break

    dev.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())