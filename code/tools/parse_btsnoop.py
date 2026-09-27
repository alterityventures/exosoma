#!/usr/bin/env python3
"""Parse an Android Bluetooth HCI snoop log and extract the GATT payload
writes the paired app sent to the watch — so we can learn the exact bytes
that start continuous HR streaming on the Anko (Jieli/MOYOUNG, Da Fit NIO).

Focus: ATT Write Request (0x12) and Write Command (0x52) to the watch's
vendor/data characteristics, decoded from L2CAP/ATT on CID 0x0004.

Usage:
  parse_btsnoop.py /path/to/btsnoop_hci.log            # all writes + reads
  parse_btsnoop.py /path/file --writes-only            # writes only (default-ish)
  parse_btsnoop.py /path/file --handles 0x0044,0x004b  # filter by handle

Pure stdlib. No Wireshark needed.
"""
import struct
import sys

HOST_TO_CTRL = 0x00
ACL = 0x02
ATT_CID = 0x0004

# ATT opcodes we care about
OP = {
    0x06: "Read Req",
    0x0c: "Read Blob Req",
    0x0f: "Read Multi Req",
    0x12: "WRITE REQ",
    0x52: "WRITE CMD",
    0x1b: "Prepare Write",
    0x1a: "Prepare Write Req",
    0x02: "Find By Type",
}
WRITE_OPS = {0x12, 0x52}


def parse_btsnoop(path):
    """Yield (ts_us, hci_type, bytes) per record.

    btsnoop record layout: 16-byte global header, then per record:
      4B orig_len, 4B incl_len, 4B packet_flags, 4B drops, 8B timestamp_us
      followed by incl_len bytes of packet data (first byte = HCI type).
    """
    with open(path, "rb") as f:
        hdr = f.read(16)
        if not hdr.startswith(b"btsnoop\x00"):
            raise ValueError("not a btsnoop file (missing magic)")
        while True:
            rh = f.read(24)
            if len(rh) < 24:
                break
            _orig, incl_len, _flags, _drops = struct.unpack(">IIII", rh[:16])
            ts = struct.unpack(">q", rh[16:24])[0]
            data = f.read(incl_len)
            if len(data) < 1:
                break
            hci_type = data[0]
            yield ts, hci_type, data[1:]


def acl_channel_records(data_bytes):
    """Yield (handle, flags, payload) L2CAP segments from one ACL frame."""
    i = 0
    d = data_bytes
    while i + 4 <= len(d):
        handle = d[i] | (d[i + 1] << 8)
        length = d[i + 2] | (d[i + 3] << 8)
        i += 4
        seg = d[i:i + length]
        i += length
        yield handle & 0x0FFF, (handle >> 12) & 0x03, seg


def reassemble_att(records):
    """records: iterable of (handle, pb, l2cap_payload). Reassemble L2CAP
    fragments per handle and yield complete ATT segments: (handle, payload)."""
    # keyed by handle -> remaining payload bytes expected
    frag = {}
    for handle, pb, seg in records:
        if len(seg) < 4:
            continue
        l2_len, cid = struct.unpack("<HH", seg[:4])
        body = seg[4:]
        if cid != ATT_CID:
            continue
        # L2CAP Length field includes the 2 CID bytes; body is post-CID
        remaining_payload = l2_len - 2
        if pb == 0 or pb == 1:
            # first (or sole, or first-frag) packet
            buf = bytearray(body)
            remaining_payload -= len(body)
        elif pb == 2 and handle in frag:
            buf = frag[handle][0]
            buf.extend(body)
            remaining_payload -= len(body)
        else:
            # continuation without a prior first frag: start fresh
            buf = bytearray(body)
            remaining_payload -= len(body)
        frag[handle] = (buf, remaining_payload)
        if remaining_payload <= 0:
            yield handle, bytes(buf)
            frag.pop(handle, None)


def decode_att(handle, payload):
    """Return (kind, dict). kind in {'write','read','other'}."""
    if not payload:
        return "other", {}
    op = payload[0]
    rest = payload[1:]
    if op in WRITE_OPS:
        if len(rest) < 3:
            return "write", {"op": op, "raw": payload.hex(" ")}
        att_handle = struct.unpack("<H", rest[:2])[0]
        value = rest[2:]
        return "write", {"op": op, "handle": att_handle,
                         "hex": value.hex(" "), "dec": list(value)}
    if op == 0x06:  # Read Request
        if len(rest) < 2:
            return "read", {"raw": payload.hex(" ")}
        return "read", {"op": op, "handle": struct.unpack("<H", rest[:2])[0]}
    if op == 0x0c:  # Read Blob Request
        if len(rest) < 2:
            return "read", {"raw": payload.hex(" ")}
        return "read", {"op": op, "handle": struct.unpack("<H", rest[:2])[0]}
    return "other", {"op": op, "raw": payload.hex(" ")}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    path = sys.argv[1]
    handles_filter = None
    if "--handles" in sys.argv:
        i = sys.argv.index("--handles")
        handles_filter = set(int(h, 16) for h in sys.argv[i + 1].split(","))

    att_segs = []
    for ts, hci_type, data in parse_btsnoop(path):
        if hci_type == ACL:
            for handle, pb, seg in acl_channel_records(data):
                att_segs.append((handle, pb, seg))

    nwrites = 0
    nreads = 0
    for handle, payload in reassemble_att(att_segs):
        kind, info = decode_att(handle, payload)
        if kind == "write":
            if handles_filter and info.get("handle") not in handles_filter:
                continue
            nwrites += 1
            h = info["handle"]
            opstr = "write-req " if info["op"] == 0x12 else "write-cmd "
            print(f"WRITE  handle=0x{h:04x} {opstr}[{info['hex']}]  dec={info['dec']}")
        elif kind == "read" and not handles_filter:
            nreads += 1
            h = info["handle"]
            print(f"READ   handle=0x{h:04x}")

    print(f"\n[{nwrites} writes, {nreads} reads extracted]")


if __name__ == "__main__":
    sys.exit(main())
