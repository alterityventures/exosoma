"""Live HID read of the Radiomaster Pocket joystick: 6s of axis/byte changes."""
import hid
import time

VID = 0x1209
PID = 0x4F54

infos = hid.enumerate(VID, PID)
print(f"{len(infos)} HID interface(s):")
for i in infos:
    print(f"  usage_page=0x{i.get('usage_page'):04x} usage=0x{i.get('usage'):04x} "
          f"product={i.get('product_string')!r}")

if not infos:
    raise SystemExit(1)

dev = hid.device()
dev.open_path(infos[0]["path"])
dev.set_nonblocking(True)
print("\nreading 6s — MOVE THE STICKS NOW ...")

t0 = time.time()
last = None
n = 0
changes = 0
while time.time() - t0 < 6:
    r = dev.read(64, timeout_ms=20)
    while r:
        n += 1
        key = tuple(r[:16])
        if key != last:
            changes += 1
            print(f"  [{n:4d}] {' '.join(f'{b:02x}' for b in r[:20])}")
            last = key
        r = dev.read(64, timeout_ms=0)

print(f"\n{n} reports, {changes} distinct states in 6s")
if changes > 3:
    print("STICKS LIVE — controller is reporting to the OS.")
else:
    print("few changes — move sticks and rerun, or check calibration")