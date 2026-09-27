#!/usr/bin/env python3
"""Enable Bluetooth HCI btsnoop logging on a rooted Android and pull the
capture file, so we can reverse how the Da Fit app starts HR on the Anko.

Run BEFORE pairing/session on the phone, so the whole handshake is captured:
  1. enable logging via settings db (root)
  2. (on the phone) open Da Fit, connect the Anko, start a continuous-HR session
  3. pull the capture and parse with parse_btsnoop.py

Usage:
  btsnoop_capture.py enable      # set logging on + restart BT
  btsnoop_capture.py pull <dir>  # pull capture(s) into <dir>
  btsnoop_capture.py status      # print logging setting + capture path
"""
import os
import subprocess
import sys


def sh(args):
    r = subprocess.run(args, capture_output=True, text=True)
    out = (r.stdout or "").strip()
    err = (r.stderr or "").strip()
    return r.returncode, out, err


def find_adb():
    # adb can be a global binary or under common macos/android paths
    import shutil
    p = shutil.which("adb")
    if p:
        return p
    for cand in ("/opt/homebrew/bin/adb",
                 "/usr/local/bin/adb",
                 os.path.expanduser("~/Library/Android/sdk/platform-tools/adb"),
                 os.path.expanduser("~/Android/Sdk/platform-tools/adb")):
        if os.path.exists(cand):
            return cand
    return None


def set_btsnoop(on):
    val = "true" if on else "false"
    # modern Android settings key; also set the legacy log path
    rc, out, err = sh(["adb", "shell", "settings", "put", "global",
                       "bluetooth_btsnoop_log_mode", val])
    if rc != 0:
        print("settings put failed:", err or out)
        return False
    print("bluetooth_btsnoop_log_mode ->", val)
    # some builds key the log on a separate global; try it too
    sh(["adb", "shell", "settings", "put", "global",
        "bluetooth_btsnoop_log_path"])
    return True


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    adb = find_adb()
    if not adb:
        print("Could not find adb. Install platform-tools or add adb to PATH.")
        return 1

    if cmd == "enable":
        rc, out, _ = sh([adb, "devices"])
        print(out)
        if not set_btsnoop(True):
            return 1
        # restart Bluetooth so logging mode applies cleanly
        print("\nRestarting Bluetooth (root)...")
        rc, out, err = sh(["adb", "shell", "su", "-c",
                           "svc bluetooth disable"])
        rc2, out2, err2 = sh(["adb", "shell", "su", "-c",
                              "svc bluetooth enable"])
        print("stopped:", rc, "started:", rc2)
        print("\nNow on the phone: open Da Fit, pair the Anko, and start a "
              "continuous-HR session for ~30s. Then run:\n"
              f"  {sys.argv[0]} pull ./captures")
        return 0

    if cmd == "status":
        rc, out, err = sh(["adb", "shell", "settings", "get", "global",
                           "bluetooth_btsnoop_log_mode"])
        print("log_mode =", out or "(unset)", err)
        rc, out, err = sh(["adb", "shell", "su", "-c",
                           "getprop persist.bluetooth.btsnoop.mode"])
        print("persist prop =", out or "(unset)", err)
        rc, out, err = sh(["adb", "shell", "su", "-c",
                           "ls -l /data/misc/bluetooth/logs/ 2>/dev/null"])
        print("log dir:\n", out or "(none)", err)
        return 0

    if cmd == "pull":
        outdir = sys.argv[2] if len(sys.argv) > 2 else "./captures"
        os.makedirs(outdir, exist_ok=True)
        # pull the whole logs dir
        rc, out, err = sh(["adb", "pull", "/data/misc/bluetooth/logs/", outdir])
        print(out or err)
        if rc != 0:
            # btsnoop_hci.log is the classic name; try a couple paths
            for p in ("/data/misc/bluetooth/logs/btsnoop_hci.log",
                      "/data/misc/bluedroid/logs/btsnoop_hci.log"):
                rc2, out2, err2 = sh([adb, "pull", p, outdir])
                if rc2 == 0:
                    print("pulled:", p)
                    print(f"parse with: {sys.argv[0]} 2>/dev/null "
                          "|| python3 tools/parse_btsnoop.py "
                          f"{outdir}/btsnoop_hci.log")
                    return 0
        print("done (no capture found if empty).")
        return 0

    if cmd == "disable":
        set_btsnoop(False)
        return 0

    print("unknown cmd:", cmd)
    return 1


if __name__ == "__main__":
    sys.exit(main())
