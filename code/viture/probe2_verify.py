"""Verify the as-executed protocol: yaw direction during turns, glasses-off moment."""
import csv
import sys

import numpy as np

d = "/Users/curtisfox/exosoma/data/probe2_headturn_run1"
poses = np.genfromtxt(d + "/poses.csv", delimiter=",", names=True)
ev = []
for row in csv.reader(open(d + "/events.csv")):
    if row[0] != "type":
        ev.append((row[0], row[1], float(row[2])))
ph = {det: t for typ, det, t in ev if typ == "phase"}

t = poses["t_host"]
yaw = poses["yaw"]
pitch = poses["pitch"]
roll = poses["roll"]

# reference: mean yaw during baseline (where "center" was)
mb = (t >= ph["baseline"]) & (t < ph["turns"])
ref = yaw[mb].mean()
print(f"baseline mean yaw (reference): {ref:.1f} deg")

mt = (t >= ph["turns"]) & (t < ph["recovery"])
yt = yaw[mt] - ref
print(f"\nTURNS phase yaw (rel to baseline ref):")
print(f"  mean {yt.mean():+.1f} deg, std {yt.std():.1f}, "
      f"range {yt.min():+.1f} to {yt.max():+.1f}")
left = (yt < -5).mean() * 100
right = (yt > 5).mean() * 100
print(f"  time spent >5deg LEFT (negative): {left:.0f}%")
print(f"  time spent >5deg RIGHT (positive): {right:.0f}%")

# also compare right-vs-left per tone cue
tones = [(det, tt) for typ, det, tt in ev if typ == "tone"]
print(f"\ntone cues: {len(tones)} (first {tones[0][0]}, last {tones[-1][0]})")
mean_after = {"L": [], "R": []}
for det, tt in tones:
    m = (t >= tt + 1.0) & (t < tt + 3.5)
    if m.any():
        mean_after[det].append((yaw[m] - ref).mean())
for k, v in mean_after.items():
    if v:
        print(f"  mean yaw 1-3.5s after {k} cue: {np.mean(v):+.1f} deg "
              f"(n={len(v)})")

# glasses-off: find a sharp orientation discontinuity in the last 90s
mrec = (t >= ph["recovery"]) & (t < ph["end"])
yr = yaw[mrec]
tr = t[mrec]
# variance in 1-s windows
print("\nrecovery pose 1-s yaw std, last 60 s (end-relative):")
end = ph["end"]
for back in range(60, 0, -10):
    m = (t >= end - back) & (t < end - back + 10)
    print(f"  t-{back:2d}s..t-{back-10:2d}s: yaw std {yaw[m].std():6.2f}, "
          f"pitch std {pitch[m].std():6.2f}")
# last pose sample time vs end
print(f"\nlast pose sample: t_end - {end - t[-1]:.1f}s "
      f"(negative = pose kept streaming past end)")
# wear-off detector: big low-freq jump in pitch/roll
dr = np.abs(np.diff(roll[mrec]))
i = dr.argmax()
print(f"largest roll jump in recovery: {dr[i]:.1f} deg at "
      f"t_end - {end - tr[i]:.1f}s")