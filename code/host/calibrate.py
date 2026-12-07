"""Fit straight-line calibrations for both sensors.

Input rows: true_mm,tof_mm,echo_us,temp_c (a flat board at measured distances).

    python calibrate.py --sim                 # use simulated rows
    python calibrate.py --csv my_board.csv    # your own measurements
Writes calib.json for fuse.py.
"""
import argparse
import json
import statistics

import numpy as np


def load(args):
    if args.sim:
        import sim_scanner
        rows = list(sim_scanner.calibration_rows())
    else:
        with open(args.csv) as f:
            rows = [r for r in f if r.strip() and not r.startswith("#")]
    data = {}
    for r in rows:
        true, tof, echo, temp = r.strip().split(",")
        data.setdefault(int(true), []).append((int(tof), int(echo), float(temp)))
    return data


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sim", action="store_true")
    p.add_argument("--csv")
    args = p.parse_args()
    data = load(args)

    true = np.array(sorted(data), dtype=float)
    tof = np.array([statistics.median(t for t, _, _ in data[d]) for d in sorted(data)])
    echo = np.array([statistics.median(e for _, e, _ in data[d]) for d in sorted(data)])
    temp = statistics.mean(x for d in data for _, _, x in data[d])
    tof_sd = np.array([statistics.stdev(t for t, _, _ in data[d]) for d in sorted(data)])

    # Laser: tof = gain * true + offset   ->   true = (tof - offset) / gain
    gain, offset = np.polyfit(true, tof, 1)
    # Sonar: echo_us = (2 / c) * true + latency   ->   c = 2 / slope
    slope, latency = np.polyfit(true, echo, 1)
    c_fit = 2.0 / slope * 1000.0          # mm/us -> m/s
    c_temp = 331.3 + 0.606 * temp

    print(f"laser : gain {gain:.4f}, offset {offset:+.1f} mm")
    print(f"sonar : latency {latency:+.1f} us, speed {c_fit:.1f} m/s "
          f"(temperature {temp:.1f} C predicts {c_temp:.1f} m/s)")
    print(" true   laser_fix  sonar_fix  laser_sd")
    for d, t, e, sd in zip(true, tof, echo, tof_sd):
        lf = (t - offset) / gain
        sf = (e - latency) * c_fit / 1000.0 / 2.0
        print(f"{d:5.0f} {lf:10.1f} {sf:10.1f} {sd:9.1f}")

    with open("calib.json", "w") as f:
        json.dump({"tof_gain": gain, "tof_offset_mm": offset,
                   "echo_latency_us": latency, "calib_temp_c": temp,
                   "speed_fit_m_s": c_fit}, f, indent=2)
    print("wrote calib.json")


if __name__ == "__main__":
    main()
