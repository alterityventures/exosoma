"""Check NWU sign convention + find when the pose stream stopped changing."""
import numpy as np

d = "/Users/curtisfox/exosoma/data/probe2_headturn_run1"
poses = np.genfromtxt(d + "/poses.csv", delimiter=",", names=True)
t = poses["t_host"]
yaw = poses["yaw"]
roll = poses["roll"]
pitch = poses["pitch"]

# last time each axis actually changed by a meaningful amount
print("per-axis: last timestamp where consecutive diff > 0.01 deg, "
      "and total samples after it")
for name, ax in (("yaw", yaw), ("pitch", pitch), ("roll", roll)):
    d_ax = np.abs(np.diff(ax))
    nz = np.nonzero(d_ax > 0.01)[0]
    if len(nz):
        last = nz[-1]
        print(f"  {name:5s}: last change at t={t[last]:.1f} "
              f"({(t[-1] - t[last]):.1f}s before end); "
              f"frozen samples after: {len(t) - last - 1}")
    else:
        print(f"  {name:5s}: no changes >0.01 deg at all!")

# how much of the tail is identical-value
print("\nlast 200 pose rows (yaw, pitch, roll):")
for i in range(-200, -1, 40):
    print(f"  t={t[i]:.1f} yaw={yaw[i]:.3f} pitch={pitch[i]:.3f} "
          f"roll={roll[i]:.3f}")

# total span of session
print(f"\npose span: {t[-1] - t[0]:.1f}s, {len(t)} samples")
# wear-off would also show as: yaw/pitch/roll all constant. check last 60s stds
m = t > t[-1] - 60
print(f"last 60s stds: yaw {yaw[m].std():.4f} pitch {pitch[m].std():.4f} "
      f"roll {roll[m].std():.4f}")