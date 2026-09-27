#!/usr/bin/env python3
"""Parse the latest python crash report (.ips) and print the crashing frames."""
import json
import glob
import os
import sys

reports = sorted(glob.glob(os.path.expanduser(
    "~/Library/Logs/DiagnosticReports/python*.ips")), key=os.path.getmtime)
if not reports:
    sys.exit("no reports")
p = reports[-1]
print("report:", p)

raw = open(p).read()
lines = raw.split("\n")
# .ips format: first line = header JSON, rest = body JSON (may span lines)
header = json.loads(lines[0])
body = json.loads("\n".join(lines[1:]))

exc = body.get("exception", {})
if isinstance(exc, list):
    exc = exc[0] if exc else {}
print("exception:", exc.get("type"), "signal:", exc.get("signal"))
print("termination:", body.get("termination", {}))

imgs = body.get("usedImages", [])
for t in body.get("threads", []):
    if t.get("triggered"):
        print(f"--- thread {t.get('id')} (triggered) ---")
        for i, fr in enumerate(t.get("frames", [])[:15]):
            idx = fr.get("imageIndex")
            name = imgs[idx].get("name", "?") if idx is not None and idx < len(imgs) else "?"
            print(f"  {i}: {name} +0x{fr.get('imageOffset', 0):x} "
                  f"{fr.get('symbol', '')} {fr.get('symbolLocation', '')}")
        break