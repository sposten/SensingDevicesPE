"""Rebuild every SVG figure in the guide.

    uv run --no-project --with numpy --with matplotlib --with scipy --with sympy \
        python figures/make_figures.py
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code" / "host"))

BLUE, RED, GREEN, INK, GRAY = "#2563eb", "#dc2626", "#16a34a", "#0f172a", "#94a3b8"
plt.rcParams.update({
    "svg.fonttype": "none", "font.size": 10, "axes.edgecolor": INK,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.spines.top": False, "mathtext.default": "regular", "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(HERE / name)
    plt.close(fig)
    print("wrote", name)


def spectra():
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.5, 4.2))
    em = [("radio", 3e3, 3e8, GRAY), ("microwave", 3e8, 3e11, BLUE),
          ("infrared", 3e11, 4e14, RED), ("vis", 4e14, 7.9e14, GREEN),
          ("UV", 7.9e14, 3e16, "#7c3aed"), ("X-ray", 3e16, 3e19, INK)]
    for name, lo, hi, c in em:
        a1.barh(0, np.log10(hi) - np.log10(lo), left=np.log10(lo), color=c,
                alpha=0.25, edgecolor=c)
        a1.text((np.log10(lo) + np.log10(hi)) / 2, 0, name, ha="center",
                va="center", fontsize=8 if len(name) < 4 else 9)
    marks = [
        (10.525e9, "10 GHz radar", -1.1, 0.92),
        (24.125e9, "24 GHz radar", +0.5, 1.28),
        (3e8 / 10.6e-6, "CO₂ 10.6 µm", -0.3, 1.28),
        (3e8 / 940e-9, "940 nm ToF", +1.0, 0.92),
    ]
    for f, lab, dx, y in marks:
        x = np.log10(f)
        a1.annotate(lab, (x, 0.4), (x + dx, y),
                    ha="center", fontsize=8,
                    arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
    a1.set_ylim(-0.6, 1.65)
    a1.set_yticks([])
    a1.set_xlabel("electromagnetic frequency, log₁₀(Hz)")
    ac = [("infrasound", 0.1, 20, GRAY), ("audible", 20, 2e4, GREEN),
          ("ultrasound", 2e4, 1e7, BLUE)]
    for name, lo, hi, c in ac:
        a2.barh(0, np.log10(hi) - np.log10(lo), left=np.log10(lo), color=c,
                alpha=0.25, edgecolor=c)
        a2.text((np.log10(lo) + np.log10(hi)) / 2, 0, name, ha="center",
                va="center", fontsize=9)
    marks = [
        (1e3, "speech", 0.0, 1.0),
        (40e3, "HC-SR04 40 kHz", -0.55, 0.92),
        (115e3, "echosounder", +0.35, 1.28),
        (3e6, "medical imaging", 0.0, 0.92),
    ]
    for f, lab, dx, y in marks:
        x = np.log10(f)
        a2.annotate(lab, (x, 0.4), (x + dx, y),
                    ha="center", fontsize=8,
                    arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
    a2.set_ylim(-0.6, 1.65)
    a2.set_yticks([])
    a2.set_xlabel("acoustic frequency, log₁₀(Hz)")
    save(fig, "fig_spectra.svg")


def hcsr04_timing():
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    t = np.linspace(0, 1400, 6000)
    trig = ((t > 20) & (t < 30)).astype(float)
    burst = np.where((t > 60) & (t < 260), np.sin(2 * np.pi * 0.04 * t), 0)
    echo = ((t > 300) & (t < 1180)).astype(float)
    ax.plot(t, trig + 4, color=INK)
    ax.plot(t, 0.45 * burst + 2.5, color=BLUE)
    ax.plot(t, echo + 0.5, color=RED)
    for y, lab in [(4.5, "TRIG (10 µs)"), (2.5, "40 kHz burst (8 cycles)"),
                   (1.0, "ECHO high = round trip")]:
        ax.text(1430, y, lab, va="center", fontsize=9)
    ax.annotate("", (300, 0.2), (1180, 0.2),
                arrowprops=dict(arrowstyle="<->", color=RED))
    ax.text(740, -0.1, "t (µs)  →  d = v t / 2", ha="center", va="top", fontsize=9)
    ax.set_xlim(0, 2100)
    ax.set_xticks([0, 250, 500, 750, 1000, 1250])
    ax.spines["bottom"].set_bounds(0, 1400)
    ax.set_ylim(-0.6, 5.3)
    ax.set_yticks([])
    ax.set_xlabel("time (µs; 10 µs TRIG, 200 µs burst, ~15 cm echo)")
    ax.spines["left"].set_visible(False)
    save(fig, "fig_hcsr04_timing.svg")


def reflection():
    fig, axs = plt.subplots(1, 3, figsize=(6.5, 2.4))
    titles = ["specular (glass, sonar on a wall)", "diffuse (paper, paint)",
              "angled specular: echo misses"]
    for ax, title in zip(axs, titles):
        ax.set_xlim(-1, 1)
        ax.set_ylim(-0.2, 1.3)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=9)
    a = axs[0]
    a.plot([-1, 1], [0, 0], color=INK, lw=2)
    a.annotate("", (0, 0), (-0.6, 1.0), arrowprops=dict(arrowstyle="->", color=RED))
    a.annotate("", (0.6, 1.0), (0, 0), arrowprops=dict(arrowstyle="->", color=BLUE))
    a = axs[1]
    a.plot([-1, 1], [0, 0], color=INK, lw=2)
    a.annotate("", (0, 0), (-0.6, 1.0), arrowprops=dict(arrowstyle="->", color=RED))
    for ang in np.radians([20, 45, 70, 90, 110, 135, 160]):
        r = 0.35 + 0.45 * np.sin(ang)          # Lambertian-ish lobe
        a.annotate("", (r * np.cos(ang), r * np.sin(ang)), (0, 0),
                   arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.8))
    a = axs[2]
    a.plot([-0.8, 0.8], [-0.1, 0.5], color=INK, lw=2)
    a.plot(0, 1.15, marker="s", color=INK)
    a.annotate("", (0, 0.2), (0, 1.1), arrowprops=dict(arrowstyle="->", color=RED))
    a.annotate("", (-0.75, 0.9), (0, 0.2), arrowprops=dict(arrowstyle="->", color=BLUE))
    save(fig, "fig_reflection.svg")


def aliasing():
    fig, ax = plt.subplots(figsize=(6.5, 2.8))
    t = np.linspace(0, 1, 2000)
    f, fs = 9.0, 10.0
    ax.plot(t, np.sin(2 * np.pi * f * t), color=GRAY, lw=1, label="true 9 Hz signal")
    ts = np.arange(0, 1.0001, 1 / fs)
    ax.plot(ts, np.sin(2 * np.pi * f * ts), "o", color=RED, label="samples at 10 Hz")
    ax.plot(t, -np.sin(2 * np.pi * 1.0 * t), color=RED, lw=1.5, ls="--",
            label="what the samples say: 1 Hz")
    ax.set_xlabel("time (s)")
    ax.set_ylabel("amplitude")
    ax.legend(loc="upper right", fontsize=8, ncol=3, frameon=False,
              bbox_to_anchor=(1, 1.2))
    save(fig, "fig_aliasing.svg")


def filtering():
    rng = np.random.default_rng(3)
    n = np.arange(200)
    true = 800 + 400 * (n > 100)
    x = true + rng.normal(0, 25, n.size)
    spikes = rng.choice(n.size, 8, replace=False)
    x[spikes] = rng.choice([0, 3000], 8)
    ma = np.convolve(x, np.ones(9) / 9, mode="valid")
    med = signal.medfilt(x, 9)
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    ax.plot(n, x, ".", color=GRAY, ms=3, label="raw readings")
    ax.plot(n[4:-4], ma, color=RED, label="moving average (9)")
    ax.plot(n, med, color=GREEN, lw=2, label="median (9)")
    ax.plot(n, true, color=INK, lw=0.8, ls=":", label="true distance")
    ax.set_ylim(500, 1500)
    ax.set_xlabel("sample number")
    ax.set_ylabel("distance (mm)")
    ax.legend(fontsize=8, ncol=2, loc="upper left", frameon=False)
    save(fig, "fig_filtering.svg")


def chirp_matched():
    fs = 200_000
    t = np.arange(0, 0.002, 1 / fs)
    pulse = signal.chirp(t, 30_000, t[-1], 50_000) * np.hanning(t.size)
    rng = np.random.default_rng(1)
    rx = rng.normal(0, 0.6, int(0.03 * fs))
    delay = int(0.0175 * fs)
    rx[delay:delay + pulse.size] += 0.4 * pulse
    mf = np.abs(signal.correlate(rx, pulse, mode="valid"))
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.5, 3.6), sharex=True)
    tr = np.arange(rx.size) / fs * 1e3
    a1.plot(tr, rx, color=GRAY, lw=0.5)
    a1.axvspan(delay / fs * 1e3, (delay + pulse.size) / fs * 1e3, color=RED, alpha=0.15)
    a1.set_ylabel("received")
    a2.plot(np.arange(mf.size) / fs * 1e3, mf, color=BLUE)
    a2.set_ylabel("matched filter")
    a2.set_xlabel("time after transmit (ms)")
    save(fig, "fig_chirp_matched.svg")


def gaussian_beam():
    lam, w0 = 650e-9, 0.5e-3
    zr = np.pi * w0 ** 2 / lam
    z = np.linspace(-4 * zr, 4 * zr, 400)
    w = w0 * np.sqrt(1 + (z / zr) ** 2)
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    ax.fill_between(z, -w * 1e3, w * 1e3, color=RED, alpha=0.15)
    ax.plot(z, w * 1e3, color=RED)
    ax.plot(z, -w * 1e3, color=RED)
    ax.plot(z, z * lam / (np.pi * w0) * 1e3, color=INK, ls=":", lw=1)
    ax.plot(z, -z * lam / (np.pi * w0) * 1e3, color=INK, ls=":", lw=1)
    ax.axvspan(-zr, zr, color=BLUE, alpha=0.08)
    ax.text(0, 1.7, r"Rayleigh range $\pm z_R$", ha="center", fontsize=9, color=BLUE)
    ax.annotate("waist w₀", (0, 0.5), (1.35, 0.0), va="center", fontsize=9,
                arrowprops=dict(arrowstyle="->", color=INK))
    ax.text(2.15 * zr, 2.25, "far field: half-angle θ = λ/(π w₀)", ha="center",
            fontsize=9)
    ax.set_ylim(-2.3, 2.65)
    ax.set_xlabel("distance along beam z (m)")
    ax.set_ylabel("beam radius w (mm)")
    save(fig, "fig_gaussian_beam.svg")


def fmcw():
    T, B = 1.0, 1.0
    t = np.linspace(0, 2 * T, 400)
    tx = np.where(t < T, B * t / T, B * (2 - t / T))
    tau = 0.15
    rx = np.interp(t - tau, t, tx, left=np.nan)
    fig, ax = plt.subplots(figsize=(6.5, 2.8))
    ax.plot(t, tx, color=BLUE, label="transmitted")
    ax.plot(t, rx, color=RED, ls="--", label="received (delayed by τ)")
    ax.annotate("", (0.65, 0.65), (0.65, 0.65 - tau), arrowprops=dict(arrowstyle="<->",
                color=INK))
    ax.text(0.68, 0.56, r"beat $f_b = (B/T)\,\tau$", fontsize=9)
    ax.annotate("", (0.35, 0.35), (0.50, 0.35), arrowprops=dict(arrowstyle="<->",
                color=INK))
    ax.text(0.32, 0.39, "τ", ha="right", va="bottom", fontsize=10)
    ax.set_xlabel("time (sweep periods)")
    ax.set_ylabel("frequency (fraction of B)")
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    save(fig, "fig_fmcw.svg")


def array_factor():
    th = np.radians(np.linspace(-90, 90, 2001))
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    for d, c, lab in [(0.5, BLUE, "spacing λ/2"), (1.9, RED, "spacing 1.9λ (16 mm at 40 kHz)")]:
        N, steer = 4, np.radians(20)
        psi = 2 * np.pi * d * (np.sin(th) - np.sin(steer))
        af = np.abs(np.sum([np.exp(1j * k * psi) for k in range(N)], axis=0)) / N
        ax.plot(np.degrees(th), 20 * np.log10(af + 1e-6), color=c, label=lab)
    ax.set_ylim(-30, 2)
    ax.axvline(20, color=INK, ls=":", lw=1)
    ax.set_xlabel("angle from broadside (degrees); steered to 20°")
    ax.set_ylabel("array response (dB)")
    ax.legend(fontsize=8, frameon=False, loc="lower center", ncol=2,
              bbox_to_anchor=(0.5, 1.0))
    save(fig, "fig_array_factor.svg")


def doppler_fft():
    fs, n = 2000, 2048
    t = np.arange(n) / fs
    rng = np.random.default_rng(4)
    fd = 2 * 1.5 * 24.125e9 / 299_792_458          # 1.5 m/s toward a 24 GHz module
    x = 0.3 * np.sin(2 * np.pi * fd * t) + rng.normal(0, 0.5, n)
    X = np.abs(np.fft.rfft(x * np.hanning(n)))
    f = np.fft.rfftfreq(n, 1 / fs)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.5, 3.6))
    a1.plot(t[:400] * 1e3, x[:400], color=GRAY, lw=0.6)
    a1.set_xlabel("time (ms)")
    a1.set_ylabel("IF signal")
    a2.plot(f, 20 * np.log10(X / X.max()), color=BLUE)
    a2.annotate(f"{fd:.0f} Hz → 1.5 m/s", (fd, 0), (fd + 150, -8), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=INK))
    a2.set_xlim(0, 1000)
    a2.set_ylim(-50, 3)
    a2.set_xlabel("frequency (Hz)")
    a2.set_ylabel("dB")
    save(fig, "fig_doppler_fft.svg")


def scans():
    import subprocess
    import scan_view, sim_scanner
    sweep = scan_view.parse(list(sim_scanner.sim_lines(sweeps=1, step=2)))[0]
    scan_view.plot_sweep(sweep, HERE / "fig_scan_raw.svg", sim_scanner.WALLS)
    host = HERE.parent / "code" / "host"
    subprocess.run([sys.executable, "calibrate.py", "--sim"], cwd=host, check=True)
    subprocess.run([sys.executable, "fuse.py", "--sim", "--out",
                    str(HERE / "fig_scan_fused.svg")], cwd=host, check=True)


if __name__ == "__main__":
    spectra(); hcsr04_timing(); reflection(); aliasing(); filtering()
    chirp_matched(); gaussian_beam(); fmcw(); array_factor(); doppler_fft()
    scans()
