#!/usr/bin/env python3
"""Probe 2 analysis: per-phase HR / RMSSD / breath from poses+ecg+events.

Usage: python probe2_analyze.py <rundir>
"""

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.signal import welch


def r_peaks(ecg_v, fs=130.0):
    w = max(int(fs * 2), 3)
    base = np.convolve(ecg_v, np.ones(w) / w, mode="same")
    z = np.abs(ecg_v - base)
    med = np.median(z)
    mad = np.median(np.abs(z - med))
    thr = med + 8 * mad
    cand = [i for i in range(1, len(z) - 1)
            if z[i] > thr and z[i] >= z[i - 1] and z[i] >= z[i + 1]]
    min_d = int(fs * 0.25)
    peaks = []
    for c in cand:
        if not peaks or c - peaks[-1] >= min_d:
            peaks.append(c)
    return peaks


def reconstruct_t(ecg):
    ts_dev = ecg["ts_device"] / 1e9
    b = np.nonzero(np.diff(ts_dev))[0]
    starts = np.concatenate([[0], b + 1])
    t = np.empty(len(ts_dev))
    for i, s in enumerate(starts):
        e = starts[i + 1] if i + 1 < len(starts) else len(ts_dev)
        t[s:e] = ecg["t_host"][s] + np.arange(e - s) / 130.0
    return t


def hrv(rrs):
    if len(rrs) < 3:
        return None
    hr = 60000.0 / (sum(rrs) / len(rrs))
    diffs = [b - a for a, b in zip(rrs, rrs[1:])]
    rmssd = math.sqrt(sum(d * d for d in diffs) / len(diffs))
    return hr, rmssd


def main():
    d = Path(sys.argv[1])
    poses = np.genfromtxt(d / "poses.csv", delimiter=",", names=True)
    ecg = np.genfromtxt(d / "ecg.csv", delimiter=",", names=True)
    events = []
    with open(d / "events.csv") as f:
        for row in csv.reader(f):
            if row and row[0] != "type":
                events.append((row[0], row[1], float(row[2])))

    phases = [(typ, det, t) for typ, det, t in events if typ == "phase"]
    print("phases:", [(p[1], round(p[2] - phases[0][2])) for p in phases])

    # skip setup in the phase table (it's pre-baseline settling)
    analysis_phases = [(det, t) for typ, det, t in phases[1:]]

    t_ecg = reconstruct_t(ecg)
    peaks = r_peaks(ecg["uv"])
    beat_t = t_ecg[peaks]
    # pair each RR with the time of the beat that STARTS it, filtering pairs
    # together so times and intervals stay aligned
    rr_pairs = [((b - a) / 130 * 1000, t_ecg[a])
                 for a, b in zip(peaks, peaks[1:])
                 if 300 <= (b - a) / 130 * 1000 <= 2000]

    t0 = phases[0][2]
    print(f"\n{'phase':10s} {'n':>4s} {'HR':>6s} {'RMSSD':>7s}")
    out = {}
    for i, (name, start) in enumerate(analysis_phases[:-1]):
        end = analysis_phases[i + 1][1]
        rrs = [rr for rr, t in rr_pairs
               if start - 1 <= t < end - 3]
        res = hrv(rrs)
        if res:
            hr, rmssd = res
            print(f"{name:10s} {len(rrs):4d} {hr:6.1f} {rmssd:7.1f}")
            out[name] = dict(n=len(rrs), hr=round(hr, 1),
                             rmssd=round(rmssd, 1))
        else:
            print(f"{name:10s}  too few beats")

    # breath per phase from pose yaw/pitch PSD
    t_p = poses["t_host"]
    fs = 1.0 / np.median(np.diff(t_p))
    print(f"\nbreath peak per phase (pose, {fs:.0f} Hz):")
    for i, (name, start) in enumerate(analysis_phases[:-1]):
        end = analysis_phases[i + 1][1]
        m = (t_p >= start) & (t_p < end)
        for ax in ("yaw", "pitch"):
            x = poses[ax][m]
            if len(x) < int(fs * 30):
                continue
            f, p = welch(x, fs=fs, nperseg=int(fs * 30))
            bm = (f >= 0.1) & (f <= 0.5)
            fx, px = f[bm], p[bm]
            if len(px):
                peak = fx[px.argmax()]
                share = px.max() / p[1:].sum() * 100
                print(f"  {name:10s} {ax:5s}: {peak:.3f} Hz "
                      f"({share:.1f}% of power)")
                out.setdefault(name, {})[f"breath_{ax}_hz"] = round(peak, 3)
                out[name][f"breath_{ax}_pct"] = round(share, 1)

    # head movement during turns: verify the client actually turned
    turns = [(det, t) for typ, det, t in events if typ == "tone"]
    if turns:
        print(f"\n{len(turns)} tone cues")
        m = (t_p >= turns[0][1] - 2) & (t_p < turns[-1][1] + 2)
        yaw_seg = poses["yaw"][m]
        print(f"yaw during turns: std {yaw_seg.std():.2f} deg, "
              f"range {yaw_seg.max() - yaw_seg.min():.1f} deg")

    with open(d / "analysis.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nwritten {d / 'analysis.json'}")

    if "baseline" in out and "turns" in out and "recovery" in out:
        b, t_, r = out["baseline"], out["turns"], out["recovery"]
        if all("rmssd" in x for x in (b, t_, r)):
            print(f"\nRMSSD: baseline {b['rmssd']} -> turns {t_['rmssd']} "
                  f"-> recovery {r['rmssd']}")
            print(f"HR:    baseline {b['hr']} -> turns {t_['hr']} "
                  f"-> recovery {r['hr']}")


if __name__ == "__main__":
    main()