"""Read scanner lines (simulated or from a serial port) and plot a 2D map.

    python scan_view.py --sim                     # no hardware needed
    python scan_view.py --port /dev/ttyACM0       # Pico or Arduino over USB
    python scan_view.py --sim --out scan.svg      # choose the output file
"""
import argparse
import math

import matplotlib
matplotlib.use("Agg")                 # draw to a file, no window needed
import matplotlib.pyplot as plt

NAIVE_SPEED = 343.0                   # m/s, the "20 degrees C" textbook value


def parse(lines):
    """Turn text lines into a list of sweeps; each sweep is a list of dicts."""
    sweeps, current = [], None
    for raw in lines:
        line = raw.strip()
        if line.startswith("#sweep"):
            current = []
            sweeps.append(current)
            continue
        if not line or line.startswith("#") or current is None:
            continue
        try:
            ang, tof, echo, temp = line.split(",")
            current.append({"angle": float(ang), "tof_mm": int(tof),
                            "echo_us": int(echo), "temp_c": float(temp)})
        except ValueError:
            print("skipping garbled line:", repr(line))
    return sweeps


def echo_to_mm(echo_us, speed_m_s=NAIVE_SPEED):
    """Round-trip time in microseconds -> one-way distance in mm."""
    if echo_us < 0:
        return -1
    return echo_us * speed_m_s / 1000.0 / 2.0


def to_xy(angle_deg, dist_mm):
    a = math.radians(angle_deg)
    return dist_mm * math.cos(a), dist_mm * math.sin(a)


def plot_sweep(sweep, out, walls=None):
    fig, ax = plt.subplots(figsize=(6.5, 4.8))
    if walls:
        for x1, y1, x2, y2, mat in walls:
            ax.plot([x1, x2], [y1, y2], color="#94a3b8", lw=3, alpha=0.6,
                    solid_capstyle="round")
    for key, conv, color, label in [
            ("tof_mm", lambda r: r["tof_mm"], "#dc2626", "laser (VL53L1X)"),
            ("echo_us", lambda r: echo_to_mm(r["echo_us"]), "#2563eb",
             "sonar (HC-SR04, 343 m/s)")]:
        pts = [to_xy(r["angle"], conv(r)) for r in sweep if r[key] >= 0]
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=12,
                   color=color, label=label)
    ax.plot(0, 0, marker="^", color="#0f172a", ms=10)
    ax.set_aspect("equal")
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("y (mm)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=2,
              frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(out)
    print(f"saved {out}: {len(sweep)} readings")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sim", action="store_true", help="use the simulator")
    p.add_argument("--port", help="serial port, e.g. /dev/ttyACM0 or COM5")
    p.add_argument("--out", default="scan.svg")
    args = p.parse_args()
    walls = None
    if args.sim:
        import sim_scanner
        lines = list(sim_scanner.sim_lines(sweeps=1, step=2))
        walls = sim_scanner.WALLS
    else:
        import serial                 # pip/uv package: pyserial
        with serial.Serial(args.port, 115200, timeout=5) as ser:
            lines, seen = [], 0
            while seen < 2:           # read until the second sweep starts
                line = ser.readline().decode(errors="replace")
                if line.startswith("#sweep"):
                    seen += 1
                if seen == 1:
                    lines.append(line)
    sweeps = parse(lines)
    plot_sweep(sweeps[0], args.out, walls)


if __name__ == "__main__":
    main()
