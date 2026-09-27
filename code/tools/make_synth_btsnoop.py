#!/usr/bin/env python3
"""Generate a self-contained synthetic btsnoop capture to test
parse_btsnoop.py: plausible Jieli/DaFit ATT writes + reads to the
Anko's characteristic handles, plus a non-ATT frame that must be skipped.

btsnoop format (what parse_btsnoop.py expects):
  global header (16B): magic "btsnoop\\x00" | version(>I)=1 | datalink(>I)=1002
  per record (24B then data): orig_len(>I) incl_len(>I) flags(>I) drops(>I)
        ts_us(>q)  |  incl_len bytes of HCI packet (first byte = HCI type)
"""
import struct

OUT = "/tmp/synth_btsnoop.log"


def acl_packet(att_bytes, acl_handle=0x0001):
    """One HCI ACL packet (HCI type 0x02) wrapping one L2CAP frame CID 0x0004."""
    l2 = struct.pack("<HH", len(att_bytes) + 2, 0x0004) + att_bytes
    acl = struct.pack("<HH", acl_handle, len(l2)) + l2
    return bytes([0x02]) + acl


def att_wrap(op, handle, value=b""):
    return acl_packet(bytes([op]) + struct.pack("<H", handle) + value)


def record(hci_payload, ts):
    rh = struct.pack(">IIII", len(hci_payload), len(hci_payload), 0, 0)
    rh += struct.pack(">q", ts)
    return rh + hci_payload


def build():
    cap = bytearray()
    cap += b"btsnoop\x00"
    cap += struct.pack(">II", 1, 1002)  # version=1, datalink=HCI_UART(H4)

    # ATT Write Command (0x52) -> handle 0x0044 : Jieli HR-start, 5 bytes
    cap += record(att_wrap(0x52, 0x0044, bytes.fromhex("fe ea 20 05")), 100_000)
    # ATT Write Command -> 0x0044 : '3'-version preamble
    cap += record(att_wrap(0x52, 0x0044, bytes.fromhex("33 0d 0a")), 200_000)
    # ATT Read Request (0x06) -> 0x0027 (battery)
    cap += record(att_wrap(0x06, 0x0027), 300_000)
    # ATT Write Request (0x12) -> 0x004b : sync, 5 bytes
    cap += record(att_wrap(0x12, 0x004b, bytes.fromhex("aa 55 01 02 03")), 400_000)
    # non-ATT L2CAP on CID 0x0002 -> must be ignored by the parser
    l2b = struct.pack("<HH", 4 + 2, 0x0002) + b"\x00\x00\x00\x00"
    cap += record(bytes([0x02]) + struct.pack("<HH", 0x0001, len(l2b)) + l2b, 500_000)
    return cap


def main():
    data = bytes(build())
    with open(OUT, "wb") as f:
        f.write(data)
    print(f"wrote {OUT}: {len(data)} bytes")


if __name__ == "__main__":
    main()
