# SensingDevicesPE — The "Pro Enough" Guide to Building Lasers, Sonar & Sensing Devices

A friendly, hands-on, safety-first guide for students, makers and young engineers who want to build the sensors behind robot vacuums, fish finders and phone depth cameras: lasers, LiDAR, sonar, radar modules and the electronics and signal processing that tie them together.

## Files in This Repository

- **[`pro-enough-sensing-devices-guide.md`](pro-enough-sensing-devices-guide.md)** — Full Markdown source (math, Mermaid diagrams, figures, tables and exercises).
- **[`pro-enough-sensing-devices-guide.html`](pro-enough-sensing-devices-guide.html)** — Standalone, offline, print-ready HTML handout.
- **[`pro-enough-sensing-devices-guide.pdf`](pro-enough-sensing-devices-guide.pdf)** — Ready-to-share PDF version.
- **[`figures/`](figures/)** — SVG figures and `make_figures.py`, which rebuilds them.
- **[`code/`](code/)** — The scanning-rangefinder project: `host/` (Python simulator, live plotter, calibration and fusion), `pico/` (MicroPython firmware) and `arduino/` (Arduino sketch).

## What's Inside

1. **Part 1: The Physics You Share With Every Sensor** — The active-sensing chain and a 90-second history (Fessenden, Langevin, Maiman, Apollo), safety rules up front, waves and the EM and acoustic spectra, time of flight for light vs. sound, Doppler, interference, attenuation and decibels, reflection and scattering (why glass, foam and angles fool sensors), and bench and Python setup.
2. **Part 2: The Electronics and Code Toolbelt** — Ohm's law and 5 V vs. 3.3 V logic, power supplies, lithium safety and grounds, transistors as switches and op-amps, photodiodes and transimpedance amplifiers, multimeters and oscilloscopes, and microcontrollers (Arduino, Pico with MicroPython, Raspberry Pi) with timing and interrupts.
3. **Part 3: Signal Processing for Sensors** — Sampling, ADCs and aliasing; noise, SNR, averaging, median and EMA filters; the FFT for Doppler speed; correlation, matched filters and chirps.
4. **Part 4: Lasers and LiDAR** — How lasers work, laser types (diode, HeNe, DPSS, fiber, CO₂), Gaussian beam optics, laser classes and safety in depth, and five projects: a break-beam alarm for your own door, VL53L1X time-of-flight ranging, a webcam diffraction-grating spectrometer, a Michelson interferometer and a free-space optical data link; then pulsed, phase-shift and FMCW LiDAR, scanning and point clouds.
5. **Part 5: Sonar, Ultrasound, Radar and Friends** — HC-SR04 internals and the speed of sound vs. temperature, underwater sonar and fish finders, chirp sonar, beamforming and phased arrays, IR proximity, Doppler radar modules used as sold, structured light and depth cameras.
6. **Part 6: Build a Scanning Rangefinder** — A servo-swept VL53L1X + HC-SR04 scanner: wiring, firmware, a 2D map in Python, calibration and error budgets, laser vs. sonar on glass, foam and angles, inverse-variance and Kalman fusion with temperature compensation, reliability, and a "My device doesn't work, now what?" playbook.
7. **Appendix A:** Cheat sheet of formulas, handy numbers, MicroPython snippets and Greek letters.
8. **Appendix B:** A–Z glossary.
9. **Appendix C:** Where to learn more (books, docs, sites, YouTube, communities).
10. **Appendix D:** Answers to every Try It Yourself problem.

## Try the Project Without Hardware

```bash
cd code/host
uv run --with numpy --with matplotlib python scan_view.py --sim --out scan.svg
uv run --with numpy python calibrate.py --sim
uv run --with numpy --with matplotlib python fuse.py --sim --out fused.svg
```

## Build

```bash
~/Claude/pe-guides-kit/.venv/bin/python ~/Claude/pe-guides-kit/build_guide.py pro-enough-sensing-devices-guide.md
uv run --no-project --with numpy --with matplotlib --with scipy --with sympy python figures/make_figures.py   # rebuild figures
```

## Safety

Hands-on lasers in this guide are Class 1 or 2 (Class 3R only with the precautions in Section 21); Class 3B and 4 are discussed, never built. Never aim a laser at people, animals, vehicles or aircraft. Radio modules are used exactly as sold. Measure your own objects and spaces, and people only with their consent.

## Read It Online

The latest edition of this guide, and the rest of the series, is free at **[proenough.com/guides](https://proenough.com/guides/)**.

## Suggest a Change

Corrections and improvements are welcome. [Open an issue](../../issues/new/choose) to flag a mistake, or send a pull request that edits `pro-enough-sensing-devices-guide.md` (the HTML and PDF are rebuilt after merging). See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the details.

## License

© 2026 Sam Posten, ProEnough LLC. Licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (see [`LICENSE`](LICENSE)). You're free to read, print, share, and adapt it, including for classes and workshops, as long as you credit "Sam Posten, ProEnough LLC (proenough.com)" and share adapted versions under the same license.
