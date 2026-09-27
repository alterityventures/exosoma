"""Robustness checks on probe 2: RR distribution per phase + sliding RMSSD."""
import csv
import sys

import numpy as np

sys.path.insert(0, ".")
from probe2_analyze import reconstruct_t, r_peaks  # noqa: E402

d = "/Users/curtisfox/exosoma/data/probe2_headturn_run1"
ecg = np.genfromtxt(d + "/ecg.csv", delimiter=",", names=True)
ev = []
for row in csv.reader(open(d + "/events.csv")):
    if row[0] != "type":
        ev.append((row[0], row[1], float(row[2])))
ph = [(det, t) for typ, det, t in ev if typ == "phase"]
t_ecg = reconstruct_t(ecg)
peaks = r_peaks(ecg["uv"])
rr_pairs = [((b - a) / 130 * 1000, t_ecg[a])
            for a, b in zip(peaks, peaks[1:])
            if 300 <= (b - a) / 130 * 1000 <= 2000]
rrs = np.array([p[0] for p in rr_pairs])
trr = np.array([p[1] for p in rr_pairs])

names = [p[0] for p in ph]
print("RR ms: p5/p50/p95 per phase")
for i, name in enumerate(names[1:-1], start=1):
    start, end = ph[i][1], ph[i + 1][1]
    m = (trr >= start) & (trr < end - 3)
    r = rrs[m]
    print(f"  {name:9s} n={len(r)} p5={np.percentile(r, 5):.0f} "
          f"p50={np.percentile(r, 50):.0f} p95={np.percentile(r, 95):.0f} "
          f"cv={r.std() / r.mean() * 100:.1f}%")

print("\nsliding 30s RMSSD (5s step):")
t0 = trr[0]
out = []
for i in range(0, int(trr[-1] - t0) - 30, 5):
    m = (trr >= t0 + i) & (trr < t0 + i + 30)
    r = rrs[m]
    if len(r) > 10:
        dr = np.diff(r)
        rm = float(np.sqrt((dr ** 2).mean()))
        out.append((i, rm))
        print(f"  t={i:3d}-{i + 30:3d}s rmssd={rm:6.1f}")

# where do phases sit in this timeline?
print("\nphase boundaries (s from first RR):")
for name, t in ph:
    print(f"  {name:9s} t={t - t0:.0f}s")