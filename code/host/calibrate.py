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
            rows = [r for r in f if r.strip() and not r.lstrip().startswith("#")]
    data = {}
    for i, r in enumerate(rows):
        parts = r.strip().split(",")
        if i == 0:
            try:
                int(parts[0])
            except ValueError:
                continue                  # skip optional CSV header row
        true, tof, echo, temp = parts
        data.setdefault(int(true), []).append((int(tof), int(echo), float(temp)))
    return data


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sim", action="store_true")
    p.add_argument("--csv")
    args = p.parse_args()
    if not args.sim and not args.csv:
        p.error("pass either --sim or --csv PATH")
    data = load(args)

    dists = sorted(data)
    valid_tof = {d: [t for t, _, _ in data[d] if t >= 0] for d in dists}
    valid_echo = {d: [e for _, e, _ in data[d] if e >= 0] for d in dists}
    dists = [d for d in dists if valid_tof[d] and valid_echo[d]]
    if len(dists) < 2:
        p.error("need valid laser and sonar readings at two or more distances")
    true = np.array(dists, dtype=float)
    tof = np.array([statistics.median(valid_tof[d]) for d in dists])
    echo = np.array([statistics.median(valid_echo[d]) for d in dists])
    temp = statistics.mean(x for d in dists for _, _, x in data[d])
    tof_sd = np.array([statistics.stdev(valid_tof[d]) if len(valid_tof[d]) > 1 else 0.0
                       for d in dists])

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
