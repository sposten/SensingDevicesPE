"""Simulated scanning rangefinder for the Pro Enough Sensing Devices guide.

Produces exactly the text lines the real firmware prints over USB serial:

    #sweep 1
    angle_deg,tof_mm,echo_us,temp_c
    ...

tof_mm is -1 when the laser has no valid reading, echo_us is -1 when the
sonar times out. The room, its materials and the sensor flaws are made up
but behave like the real parts: the laser sees through glass, the sonar
bounces off it; foam swallows sonar; steep angles deflect sonar away.
"""
import math
import random

# Room in millimetres. Scanner at (0, 0) looking along +y; angle 0 = +x.
WALLS = [  # (x1, y1, x2, y2, material)
    (-2000, -100, 2000, -100, "wall"),
    (2000, -100, 2000, 3000, "wall"),
    (2000, 3000, -2000, 3000, "wall"),
    (-2000, 3000, -2000, -100, "wall"),
    (-1500, 1800, -500, 1800, "glass"),   # glass panel
    (600, 2200, 1600, 2200, "foam"),      # front of a sofa
    (600, 2200, 600, 2900, "foam"),
    (1300, 700, 1800, 1200, "wall"),      # board leaning at 45 degrees
    (-1000, 800, -600, 800, "wall"),      # cardboard box, front face
    (-1000, 800, -1000, 1100, "wall"),
    (-600, 800, -600, 1100, "wall"),
]

ROOM_TEMP_C = 30.0     # warm room: the naive 343 m/s assumption is wrong
TOF_OFFSET_MM = 15.0   # constant offset the laser sensor adds
TOF_GAIN = 0.995       # small scale error
ECHO_LATENCY_US = 40.0 # sonar module's fixed delay before echo goes high
MAX_MM = 4000.0


def speed_of_sound(temp_c):
    """Speed of sound in dry air, m/s (linear approximation)."""
    return 331.3 + 0.606 * temp_c


def cast(angle_deg, skip_glass=False):
    """Nearest hit along a ray: (distance_mm, material, incidence_deg)."""
    a = math.radians(angle_deg)
    dx, dy = math.cos(a), math.sin(a)
    best = (math.inf, None, 0.0)
    for x1, y1, x2, y2, mat in WALLS:
        if skip_glass and mat == "glass":
            continue
        ex, ey = x2 - x1, y2 - y1
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = (x1 * ey - y1 * ex) / den          # distance along the ray
        u = (x1 * dy - y1 * dx) / den          # position along the segment
        if t > 1e-6 and 0.0 <= u <= 1.0 and t < best[0]:
            nx, ny = ey, -ex                   # segment normal
            cosi = abs(dx * nx + dy * ny) / math.hypot(nx, ny)
            best = (t, mat, math.degrees(math.acos(min(1.0, cosi))))
    return best


def laser_mm(angle_deg, rng):
    """VL53L1X-like reading: narrow beam, sees through glass most of the time."""
    d, mat, _ = cast(angle_deg)
    if mat == "glass" and rng.random() > 0.1:   # 90%: light goes through
        d, mat, _ = cast(angle_deg, skip_glass=True)
    if d > MAX_MM:
        return -1
    sigma = 3.0 + 0.004 * d
    if mat == "foam":                            # dark fabric: noisier
        sigma *= 2
    return round(TOF_GAIN * d + TOF_OFFSET_MM + rng.gauss(0, sigma))


def sonar_us(angle_deg, temp_c, rng, half_cone=12.0, rays=13):
    """HC-SR04-like echo time: wide cone, nearest surface that echoes back."""
    best = math.inf
    for k in range(rays):
        a = angle_deg - half_cone + 2 * half_cone * k / (rays - 1)
        d, mat, inc = cast(a)
        if mat == "foam" and rng.random() > 0.15:   # foam soaks up sound
            continue
        if inc > 35.0:                              # specular: echo misses us
            continue
        best = min(best, d)
    if best > MAX_MM:
        return -1
    c = speed_of_sound(temp_c) * 1000.0             # mm/s
    t_us = 2.0 * best / c * 1e6 + ECHO_LATENCY_US
    return round(t_us + rng.gauss(0, 15.0))


def sim_lines(sweeps=1, step=2, seed=1):
    """Yield the same text lines the firmware would send."""
    rng = random.Random(seed)
    for s in range(1, sweeps + 1):
        yield f"#sweep {s}"
        angles = range(0, 181, step) if s % 2 else range(180, -1, -step)
        for ang in angles:
            temp = round(ROOM_TEMP_C + rng.gauss(0, 0.1), 1)
            yield f"{ang},{laser_mm(ang, rng)},{sonar_us(ang, temp, rng)},{temp}"


def calibration_rows(distances=(300, 600, 900, 1200, 1800, 2400),
                     repeats=20, seed=2):
    """Rows of true_mm,tof_mm,echo_us,temp_c for a flat board straight ahead."""
    rng = random.Random(seed)
    c = speed_of_sound(ROOM_TEMP_C) * 1000.0
    for true in distances:
        for _ in range(repeats):
            sigma = 3.0 + 0.004 * true
            tof = round(TOF_GAIN * true + TOF_OFFSET_MM + rng.gauss(0, sigma))
            echo = round(2 * true / c * 1e6 + ECHO_LATENCY_US + rng.gauss(0, 15))
            yield f"{true},{tof},{echo},{ROOM_TEMP_C}"


if __name__ == "__main__":
    for line in sim_lines(sweeps=1, step=30):
        print(line)
