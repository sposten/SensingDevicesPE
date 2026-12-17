"""Apply calibration + temperature compensation, then fuse laser and sonar.

    python calibrate.py --sim && python fuse.py --sim --out fused.svg
"""
import argparse
import json
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from scan_view import parse, to_xy


def speed_of_sound(temp_c):
    return 331.3 + 0.606 * temp_c


def corrected(r, cal):
    """Return (laser_mm, sonar_mm); None where a sensor had no reading."""
    laser = sonar = None
    if r["tof_mm"] >= 0:
        laser = (r["tof_mm"] - cal["tof_offset_mm"]) / cal["tof_gain"]
    if r["echo_us"] >= 0:
        c = speed_of_sound(r["temp_c"])                  # m/s, live temperature
        sonar = (r["echo_us"] - cal["echo_latency_us"]) * c / 1000.0 / 2.0
    return laser, sonar


def fuse(laser, sonar):
    """Combine two readings.

    Returns (map_mm, label, arc_mm): map_mm is a point we trust on the beam
    axis; arc_mm is a sonar range we can't pin to an angle (draw it as an arc).
    """
    if laser is None and sonar is None:
        return None, "none", None
    if sonar is None:
        return laser, "laser only", None
    if laser is None:
        return None, "sonar only", sonar
    var_l = (3 + 0.004 * laser) ** 2                  # laser: a few mm
    var_s = (10 + 0.01 * sonar) ** 2                  # sonar: coarser
    if abs(laser - sonar) <= 3 * math.sqrt(var_l + var_s):
        w_l, w_s = 1 / var_l, 1 / var_s              # inverse-variance weights
        return (w_l * laser + w_s * sonar) / (w_l + w_s), "agree", None
    if sonar < laser:   # something nearer in the cone: glass, or off-axis
        return laser, "sonar nearer", sonar
    return laser, "sonar farther (echo deflected)", None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sim", action="store_true")
    p.add_argument("--log", help="a saved serial log instead of the simulator")
    p.add_argument("--out", default="fused.svg")
    args = p.parse_args()
    with open("calib.json") as f:
        cal = json.load(f)
    walls = None
    if args.sim:
        import sim_scanner
        lines = list(sim_scanner.sim_lines(sweeps=1, step=2))
        walls = sim_scanner.WALLS
    else:
        with open(args.log) as f:
            lines = f.readlines()
    sweep = parse(lines)[0]

    colors = {"agree": "#16a34a", "laser only": "#dc2626",
              "sonar nearer": "#7c3aed", "sonar only": "#2563eb",
              "sonar farther (echo deflected)": "#f59e0b"}
    fig, ax = plt.subplots(figsize=(6.5, 4.9))
    if walls:
        for x1, y1, x2, y2, _ in walls:
            ax.plot([x1, x2], [y1, y2], color="#94a3b8", lw=3, alpha=0.6)
    counts = {}
    for r in sweep:
        d, label, arc = fuse(*corrected(r, cal))
        counts[label] = counts.get(label, 0) + 1
        first = counts[label] == 1
        if arc is not None:                  # sonar: "something, somewhere here"
            angs = [r["angle"] + k for k in range(-12, 13, 3)]
            xs, ys = zip(*(to_xy(a, arc) for a in angs))
            ax.plot(xs, ys, color="#2563eb", lw=0.8, alpha=0.35)
        if d is not None:
            x, y = to_xy(r["angle"], d)
            ax.scatter(x, y, s=14, color=colors[label],
                       label=label if first else None)
    ax.plot(0, 0, marker="^", color="#0f172a", ms=10)
    ax.set_aspect("equal")
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("y (mm)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=2,
              frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(args.out)
    for k, v in sorted(counts.items()):
        print(f"{v:3d}  {k}")
    print(f"saved {args.out}")


if __name__ == "__main__":
    main()
