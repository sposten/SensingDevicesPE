# The "Pro Enough" Guide to Building Lasers, Sonar & Sensing Devices

**By Sam Posten, ProEnough LLC** · [proenough.com](https://proenough.com) · Edition 1.0 (December 2026) · Free under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

Welcome! If you've ever watched a robot vacuum map a living room, waved at a phone that unlocked itself, or wondered how a fish finder "sees" through murky water, you've already met the devices this guide is about. They all do the same trick: send out a wave, listen for what comes back, and turn the delay, the strength or the change in pitch into a number you can use. This guide is for students, makers and young engineers who want to build those devices themselves, not just read about them.

You don't need a physics degree or a lab. You need high-school algebra, a laptop, a few modules that cost about as much as a pizza, and the willingness to measure something twice. Being **Pro Enough** here means: you can explain why light and sound behave differently, wire a sensor to a microcontroller without letting the smoke out, read its datasheet and its timing diagram, write the code that turns raw readings into distances, check those distances against a tape measure, and tell when a number is nonsense. Everything past that (custom optics, RF design, building your own LiDAR from discrete parts) you can learn when a project calls for it.

This guide also takes **safety** more seriously than any other in the series, because lasers can blind, power supplies can bite and batteries can burn. Section 2 lays out the rules up front, and Section 21 goes deep on laser classes. The short version: everything you build here uses Class 1 or Class 2 lasers (or Class 3R with explicit precautions), radio modules exactly as sold, and sensors pointed at your own stuff.

**Part 1** covers the shared physics (waves, time of flight, Doppler, interference, reflection). **Part 2** is the electronics and code toolbelt, **Part 3** signal processing, **Part 4** lasers and LiDAR with five small projects, and **Part 5** sonar, radar modules and depth cameras. **Part 6** is one running project, **Build a Scanning Rangefinder**: a servo-swept laser and sonar pair that maps a room, streams to Python on your laptop, gets calibrated, gets fooled by glass and foam, and gets smarter through sensor fusion and temperature compensation, ending with a "My device doesn't work, now what?" playbook. The laptop code runs against a simulator in the repository, so you can follow along before your parts arrive.

*Last updated: December 2026. Module names, breakout boards, library versions and laser regulations change; check the current datasheet and your local rules before you buy or build.*

---

## Part 1: The Physics You Share With Every Sensor

### 1. Why Build Sensing Devices? (And the 90-Second History Lesson)

Every active sensor in this guide is the same machine wearing a different costume. It **emits** something (a light pulse, a sound burst, a radio wave), the wave **travels** through a medium, **interacts** with a target, and some of it **returns** to a receiver, which **amplifies** it, **digitizes** it and **processes** it into a number. Once you see that chain, a laser rangefinder, a bat, a fish finder and a police radar gun stop being four topics and become one.

```mermaid
flowchart LR
    A["Emitter (laser, piezo, antenna)"] --> B["Medium (air, water, glass)"]
    B --> C["Target (reflects, scatters, absorbs)"]
    C --> D["Receiver (photodiode, piezo, antenna)"]
    D --> E["Amplifier and filter"]
    E --> F["ADC or timer"]
    F --> G["Code: distance, speed, map"]
```
*Figure 1. The active-sensing chain. Every device in this guide is some version of this.*

Why build them instead of buying them? Because the skills transfer. Calibrate a \$4 ultrasonic module against a tape measure and you understand what a self-driving car's sensor team argues about all day: noise, bias, blind spots, and how to combine two imperfect sensors into one better answer.

#### The 90-Second History

1. **1912–1918, sonar is born out of disaster and war.** After the *Titanic* sank in 1912, inventors raced to detect icebergs with sound. Reginald Fessenden demonstrated an underwater oscillator in 1914 that picked up echoes from an iceberg about two miles off. During World War I, Paul Langevin in France used **piezoelectric quartz** to send and receive ultrasound underwater to hunt submarines. That piezo trick is still inside every ultrasonic module you'll buy.
2. **1917, Einstein's footnote.** Albert Einstein worked out that light can **stimulate** an excited atom to emit an identical photon. It sat as theory for decades.
3. **1930s–1940s, radar.** Several countries developed radio detection and ranging in parallel, and it shaped the outcome of World War II. Radar's math (echo delay, Doppler) is the same math as sonar's.
4. **1960, the laser.** Theodore Maiman at Hughes Research Laboratories made the first working laser, a flash-pumped ruby crystal, in May 1960. Within a year there were gas lasers, and within a few more, semiconductor lasers.
5. **1969–1971, lasers measure the Moon.** Apollo astronauts left retroreflectors on the lunar surface, and observatories still bounce laser pulses off them to measure the Earth–Moon distance to centimetres. Apollo 15 carried a laser altimeter, an early LiDAR.
6. **Today, sensing is everywhere.** Phones carry time-of-flight sensors and LiDAR scanners, cars carry radar and cameras, and a laser ranging chip the size of a grain of rice costs a few dollars.

> **Try It Yourself (3 mins):** Pick three devices around you (a phone, a car, a smart speaker, a TV remote, a doorbell camera). For each, guess what it emits, what it receives and what number it computes. Write them down as chains like Figure 1. You'll revisit your guesses at the end of Part 5.

### 2. Safety First: The Rules This Guide Lives By

Most hobby electronics is forgiving: the worst you usually lose is a \$5 part. Sensing devices are different because some of them emit energy that can hurt **someone else** who never agreed to be part of your experiment. So before any physics, here are the rules. They aren't fine print; they shape every project in the guide.

#### Lasers

Your retina is the most vulnerable tissue in your body to light, because the eye's lens focuses a collimated beam to a tiny spot, multiplying its intensity by a factor in the tens of thousands or more. A beam that feels harmless on your hand can burn a permanent blind spot into the centre of your vision in a fraction of a second, and retinal damage doesn't hurt while it happens.

- **Hands-on builds in this guide use Class 1 or Class 2 lasers only** (Class 2 means visible, at most 1 mW). A few projects note where a **Class 3R** module (visible, at most 5 mW) is acceptable *with* the precautions in Section 21. **Class 3B and Class 4 are discussed, never built.** That rules out burning, engraving, "pop a balloon" lasers and anything sold as a "high-power pointer."
- **Never aim a laser at people, animals, vehicles or aircraft.** Aiming a laser at an aircraft is a federal crime in the United States and illegal in many other countries; pilots have been temporarily blinded on approach.
- **No dazzlers, no "laser microphones" aimed at other people's windows**, nothing designed to interfere with someone's vision or to eavesdrop.
- **Keep beams below eye level and terminated** on a matte target, and remove reflective jewelry and watches when aligning optics.
- **Cheap pointers lie.** A 2013 NIST study tested 122 laser pointers and found about 90% of green and 44% of red ones exceeded the US legal limit for their class, some by more than ten times. Treat an unknown pointer as more powerful than its label.

#### Electricity and stored energy

- Everything in this guide runs from USB (5 V) or small low-voltage supplies. **Never work on mains (wall power) wiring.**
- **High voltage hides in old gear.** Helium-neon laser power supplies run at thousands of volts and can hold a charge after unplugging; camera flash capacitors hold a nasty jolt. Section 19 explains the hazard; the rule is: don't open them.
- **Lithium batteries** can catch fire when punctured, shorted or overcharged. Section 9 covers handling.

#### Sound and ultrasound

- Audible test signals stay at comfortable volume. Your hearing doesn't grow back either.
- Ultrasonic rangers are silent to you but audible to many pets and wildlife. Don't run them continuously near animals, and never build "repellers." Underwater transmitters have local rules in some waters, and marine mammals are sensitive to sound (Section 29).

#### Radio

- **Radar modules are used unmodified, and only in bands allowed where you live.** Don't modify transmit power, antennas or frequency—doing so can break radio laws and interfere with other services. In the US, low-power modules operate in FCC Part 15 bands (with personal home-built prototypes covered under 47 CFR § 15.23), but cheap bare boards rarely carry their own FCC ID or European CE/ETSI approval, and allowed frequencies vary by country (Section 32).

#### People and privacy

- **Measure your own objects, your own rooms, and people only with their agreement.** A tripwire on your own bedroom door is a fun project; a hidden sensor logging when your roommate comes home is surveillance. If a project involves other people at all, ask them first.

> [!WARNING]
> **If anything in a project contradicts these rules, the rules win.** If a step makes you uneasy, stop and ask a teacher, a makerspace mentor or a local laser safety officer. "Pro enough" includes knowing when not to do something.

> **Try It Yourself (5 mins):** Find the label on any laser product you own (a pointer, a level, a barcode scanner, a printer's service sticker). Write down its class, wavelength and power. If it has no label, or says "5 mW" with no class, put it aside for now; Section 21 explains how to think about it.

### 3. Waves in One Page

Light, sound and radio are all **waves**: a disturbance that carries energy from place to place without carrying the medium along with it. Picture a stadium wave: each fan only stands up and sits down, but the wave travels around the whole stadium. Sound is a pressure wave that pushes air molecules back and forth. Light and radio are electromagnetic waves: oscillating electric and magnetic fields that need no medium at all, which is why sunlight crosses empty space and sound doesn't. (The Pro Enough Guide to Physics goes deeper on waves; here's what a builder needs.)

Every wave has a **frequency** $f$ (oscillations per second, in hertz), a **wavelength** $\lambda$ (distance between crests, in metres) and a **speed** $v$, tied together by one equation you'll use constantly:

$$
v = f\,\lambda
$$

**Worked example: why ultrasound and radar have "similar" wavelengths.** An HC-SR04 ultrasonic module emits at $f = 40\ \text{kHz}$ into air, where sound travels at about $343\ \text{m/s}$:

$$
\lambda = \frac{v}{f} = \frac{343\ \text{m/s}}{40\,000\ \text{Hz}} \approx 8.6\ \text{mm}
$$

A 24 GHz radar module emits radio waves at the speed of light, $c = 299\,792\,458\ \text{m/s}$ (exact, by definition of the metre):

$$
\lambda = \frac{299\,792\,458\ \text{m/s}}{24.125 \times 10^{9}\ \text{Hz}} \approx 12.4\ \text{mm}
$$

Completely different physics, nearly the same wavelength. And wavelength is what controls a lot of practical behavior: how wide the beam spreads, how small an object you can detect, and how rough a surface looks to the wave.

#### The two spectra

Electromagnetic waves span from radio (kilometres long) through microwaves, infrared, visible light (about 400–700 nm) and beyond. Acoustic waves span from infrasound below 20 Hz, through the audible band (about 20 Hz to 20 kHz for young ears), to ultrasound above 20 kHz. Figure 2 marks where the devices in this guide live.

![Two horizontal bands on log-frequency axes. Top: radio, microwave, infrared, visible, UV and X-ray, with 10 GHz and 24 GHz radar, 940 nm time-of-flight and CO2 laser marked. Bottom: infrasound, audible and ultrasound, with speech, the 40 kHz HC-SR04, a 115 kHz echosounder and medical imaging marked.](figures/fig_spectra.svg)

*Figure 2. Where our sensors live on the electromagnetic (top) and acoustic (bottom) spectra.*

A useful rule of thumb: **a wave mostly ignores features much smaller than its wavelength.** A surface with bumps far smaller than $\lambda$ acts like a mirror (specular); a surface with bumps comparable to or bigger than $\lambda$ scatters in all directions (diffuse). Painted drywall is a mirror to 8.6 mm ultrasound and a rough scatterer to 650 nm red light. Remember that; it's the root of half the weird readings in Part 6.

> **Try It Yourself (5 mins):** By hand, compute the wavelength of (a) a 115 kHz echosounder in water ($v \approx 1480\ \text{m/s}$), (b) a 10.525 GHz radar module, (c) a 940 nm infrared laser expressed as a frequency. Then check with Python:
> ```python
> c = 299_792_458
> print(1480 / 115e3, c / 10.525e9, c / 940e-9)
> ```

### 4. Light vs. Sound: Speed, Time of Flight and the Round Trip

The most common way to measure distance with a wave is **time of flight (ToF)**: send a pulse, start a stopwatch, stop it when the echo returns. The pulse travels out *and back*, so the one-way distance is half the round trip:

$$
d = \frac{v\,t}{2}
$$

That factor of 2 is the single most common bug in rangefinder code. Write it on a sticky note.

**Worked example: one metre, two waves.** How long is the round trip to a wall 1 m away?

$$
\begin{aligned}
t_{\text{sound}} &= \frac{2d}{v} = \frac{2 \times 1\ \text{m}}{343\ \text{m/s}} \approx 5.83\ \text{ms} \\
t_{\text{light}} &= \frac{2d}{c} = \frac{2 \times 1\ \text{m}}{2.998 \times 10^{8}\ \text{m/s}} \approx 6.67\ \text{ns}
\end{aligned}
$$

Light is about 874,000 times faster. That ratio decides everything about how the two kinds of sensor are built:

| | Ultrasonic (air) | Laser / optical |
| :--- | :--- | :--- |
| Round trip for 1 m | about 5.8 ms | about 6.7 ns |
| Time resolution for 1 mm | about 5.8 µs | about 6.7 ps |
| Can a microcontroller time it directly? | Yes, easily | No: needs special chips |
| Typical beam width | wide (15–30°) | narrow (a few degrees or less) |
| Fooled by | soft materials, steep angles | glass, mirrors, black surfaces, sunlight |

Microsecond timing is trivial for a microcontroller running at 100+ MHz, so ultrasonic ranging is easy to build from scratch. Picosecond timing is not: a laser ToF chip like the VL53L1X contains single-photon detectors and dedicated timing circuits that build a histogram of photon arrival times over many pulses (Section 23). You don't time light with a `for` loop.

The speed you plug in matters too. Light in air is within 0.03% of $c$; sound in air changes by about 0.6 m/s per °C (Section 28), so a rangefinder calibrated in a cold garage reads short in a hot attic. Underwater, sound travels at roughly 1,480 m/s, more than four times faster than in air.

> [!TIP]
> **Unit discipline saves hours.** Keep distances in millimetres and times in microseconds in your firmware, and convert in one place. Sound in air is about **0.343 mm/µs**, so `d_mm = t_us * 0.343 / 2`. The HC-SR04 datasheet's "divide microseconds by 58 to get centimetres" is the same formula with the speed baked in.

> **Try It Yourself (4 mins):** An echo arrives 17.5 ms after the ping. How far away is the target in air at 20 °C? Under fresh water? Then: how far does light travel in one nanosecond? (Answer in Appendix D; the last one is worth memorizing.)

### 5. Doppler, Interference and Attenuation

Time of flight tells you *where*. Three more wave effects tell you *how fast*, *how precisely* and *how far you can see*.

#### Doppler: the pitch of motion

When a target moves toward you, each successive crest of the reflected wave has a shorter trip, so the crests arrive bunched up: higher frequency. Moving away: lower. You've heard it in a passing siren. For an echo from a target moving at speed $v_r$ toward the sensor (with $v_r$ much less than the wave speed $c$), the shift counts twice, once on the way out and once on the way back:

$$
f_D \approx \frac{2\,v_r\,f_0}{c}
$$

**Worked example.** A 24.125 GHz radar module watches a person walking toward it at 1.5 m/s:

$$
f_D = \frac{2 \times 1.5 \times 24.125 \times 10^{9}}{299\,792\,458} \approx 241\ \text{Hz}
$$

That's the beautiful part: a 24 GHz signal you could never digitize on a hobby board becomes a 241 Hz tone the module hands you on an output pin, which any microcontroller can sample (Section 32). For a 40 kHz ultrasonic sensor and a target moving at 1 m/s, the same formula gives about 233 Hz.

#### Interference: waves adding up

When two waves overlap, they add. Crest meets crest: **constructive** interference, a bigger wave. Crest meets trough: **destructive**, they cancel. To see stable interference you need waves with a fixed phase relationship, called **coherence**. Lasers are coherent over a **coherence length** that can be millimetres for a cheap diode or tens of centimetres for a helium-neon laser; a light bulb is coherent over about a micrometre. Interference is how the Michelson interferometer in Section 25 measures distances smaller than a wavelength, and it's also why laser light looks grainy (speckle) on a wall.

#### Attenuation: why signals fade

A wave weakens with distance for two reasons. **Spreading**: energy from a small source spreads over a growing sphere, so intensity falls as $1/r^2$. **Absorption and scattering**: the medium soaks some up, by a fixed fraction per metre. Ultrasound in air at 40 kHz loses on the order of a decibel per metre to absorption, which is a big reason hobby sonar tops out around 4–5 m.

Engineers measure these ratios in **decibels**:

$$
\text{dB} = 10 \log_{10}\!\left(\frac{P_2}{P_1}\right)
$$

So $+3$ dB is about double the power, $+10$ dB is ten times, $-20$ dB is one hundredth. For an echo from a small target, the signal spreads out *and* the echo spreads back, so received power falls as $1/r^4$: doubling the distance costs $10\log_{10}(16) \approx 12$ dB. For a big flat wall, the wall acts like a mirror and you see an image of your own transmitter at distance $2r$, so it's only $1/r^2$: 6 dB per doubling. That's why walls are easy and pencils are hard.

> **Try It Yourself (5 mins):** (a) A 10.525 GHz module sees a ball rolling toward it. The output tone is 140 Hz. How fast is the ball? (b) Your echo is 30 dB weaker at 3 m than at 0.5 m. Is the target behaving more like a wall ($1/r^2$) or a small object ($1/r^4$)? Check with `import math; print(10*math.log10((3/0.5)**2), 10*math.log10((3/0.5)**4))`.

### 6. Reflection and Scattering: Why Glass, Foam and Angles Matter

A sensor only "sees" a target if enough of its wave comes back to the receiver. Three things decide that: how much reflects at the surface, which direction it goes, and how much gets absorbed.

#### How much reflects: impedance mismatch

When a wave hits a boundary between two materials, part reflects. The bigger the mismatch, the stronger the reflection. For sound, the mismatch is in **acoustic impedance** $Z = \rho v$ (density times speed of sound). For a wave hitting the boundary head-on, the fraction of power reflected is:

$$
R = \left(\frac{Z_2 - Z_1}{Z_2 + Z_1}\right)^2
$$

Air has $Z \approx 1.2 \times 343 \approx 410$ in SI units (Pa·s/m); glass is around $1.3 \times 10^{7}$. Plug in and $R$ is 0.9999: sound bounces off glass, walls and water almost perfectly. That's good for sonar, and it's also why an air sonar can't see into water: the surface is a near-perfect mirror.

For light hitting glass head-on, the matching formula uses refractive index $n$ (about 1.5 for glass, 1.0 for air):

$$
R = \left(\frac{n_2 - n_1}{n_2 + n_1}\right)^2 = \left(\frac{0.5}{2.5}\right)^2 = 0.04
$$

Only **4%** reflects at each surface; the rest goes straight through. So a laser rangefinder aimed at a window mostly measures whatever is *behind* the window. Sonar sees the glass; the laser sees through it. Section 37 turns this into a feature.

#### Which direction: specular vs. diffuse

Recall the rule from Section 3: features smaller than a wavelength look smooth. A **specular** (mirror-like) surface sends the reflection off at the same angle it came in. A **diffuse** surface scatters it in all directions, so some always comes back to you.

![Three panels. Left: a ray hits a flat surface and bounces off at the mirror angle. Center: a ray hits a rough surface and scatters in many directions. Right: a sensor above a tilted surface sends a ray down; the specular reflection goes off to the side and never returns.](figures/fig_reflection.svg)

*Figure 3. Specular reflection, diffuse scattering, and the steep-angle problem that makes sonar miss tilted surfaces.*

To 8.6 mm ultrasound, a painted wall is a mirror. Point the sonar straight at it and the echo comes right back. Tilt the wall 40° and the echo sails off to the side: the sensor reports nothing, or worse, reports a *different* wall the echo bounced to later. To 940 nm infrared, the same wall is diffuse, so the laser sees it at almost any angle.

#### How much is absorbed

Soft, porous materials (foam, curtains, sofas, fur, heavy coats) convert sound into a tiny bit of heat. Sonar aimed at a couch often gets no echo at all. Optical sensors struggle with the opposite: very dark matte surfaces absorb light, and shiny metal or mirrors throw the beam somewhere else entirely.

Section 37 turns all of this into a table you'll test with real objects.

> **Try It Yourself (5 mins):** Compute $R$ for sound going from water ($Z \approx 1.48 \times 10^{6}$) into air ($Z \approx 410$). What does that tell you about putting an air ultrasonic sensor on the side of a fish tank? Then shine a flashlight at a window at night from inside: how much reflection do you see compared to the light going through?

### 7. Setting Up Your Bench and Python

You need three kinds of tools: a Python setup on your laptop for analysis, a way to program the microcontroller, and some hand tools and parts.

#### Python on the laptop

Every host-side example uses Python 3 with NumPy, SciPy and matplotlib. The fastest setup is **uv**, which installs Python and packages per command without polluting your system (the Pro Enough New User's Guide to Linux explains terminals if you're new to them):

```bash
# macOS / Linux (Windows: see docs.astral.sh/uv for the PowerShell one-liner)
curl -LsSf https://astral.sh/uv/install.sh | sh
uv run --with numpy --with scipy --with matplotlib python -c "import numpy; print(numpy.__version__)"
```

Run any script from this guide the same way: `uv run --with numpy --with scipy --with matplotlib --with pyserial python script.py`. Jupyter works too (`uv run --with jupyterlab --with numpy --with matplotlib jupyter lab`). For quick graphs, Desmos and GeoGebra in a browser are great; Wolfram Alpha is handy for checking arithmetic.

The guide's repository has a `code/` folder: `code/host/` holds the laptop scripts (including a simulator of the Part 6 scanner), `code/pico/` the MicroPython firmware, and `code/arduino/` the Arduino version.

#### Programming the microcontroller

- **Raspberry Pi Pico or Pico 2 with MicroPython:** download the MicroPython `.uf2` for your board from micropython.org, hold BOOTSEL while plugging in, and drag the file onto the drive that appears. Then use **Thonny** (a beginner-friendly editor with a MicroPython mode) or **mpremote** from the terminal:

```bash
uv tool install mpremote        # one-time install
mpremote connect list           # find the board
mpremote cp main.py :main.py    # copy a file onto the board
mpremote repl                   # interactive prompt (Ctrl+] to exit)
```

- **Arduino:** install **Arduino IDE 2** (or `arduino-cli` if you like terminals). Arduino code is C++; the Pro Enough Guide to C covers the language underneath it.

#### Parts for this whole guide

Prices are rough ranges in US dollars as of late 2026 and vary a lot by seller.

| Part | Used in | Rough price |
| :--- | :--- | :--- |
| Raspberry Pi Pico 2 (or Pico) with headers | Most projects | \$5–10 |
| Arduino Uno R4 Minima or R3 (optional) | Arduino versions | \$15–30 |
| Solderless breadboard and jumper wires | Everything | \$5–15 |
| HC-SR04 ultrasonic module | Sections 28, 33–39 | \$2–5 |
| VL53L1X time-of-flight breakout | Sections 23, 33–39 | \$10–25 |
| SG90 or MG90S micro servo | Part 6 | \$3–8 |
| DS18B20 temperature sensor + 4.7 kΩ resistor | Part 6 | \$2–6 |
| Class 2 (≤ 1 mW) 650 nm laser module, labeled | Sections 22, 25, 26 | \$3–10 |
| Photodiode (e.g. BPW34) and MCP6002 op-amp | Sections 11, 22, 26 | \$2–5 |
| Assorted resistors, capacitors, 2N2222 transistors | Part 2 | \$5–15 |
| Diffraction grating sheet (500–1000 lines/mm) | Section 24 | \$5–15 |
| Digital multimeter | Everything | \$20–60 |
| Oscilloscope (optional but wonderful) | Section 12 | \$50–450 |

> [!NOTE]
> **No hardware yet? You can still do Part 6.** The scanner's laptop code runs against `code/host/sim_scanner.py`, which prints exactly what the real firmware prints. Swap `--sim` for `--port` when your parts arrive.

> **Try It Yourself (5 mins):** Install uv, then run `uv run --with numpy python -c "import numpy as np; print(np.linspace(0, 1, 5))"`. If you have a Pico, flash MicroPython and type `print("hello from", __import__("sys").platform)` at the REPL.

---

## Part 2: The Electronics and Code Toolbelt

### 8. Ohm's Law, Power and Logic Levels

Almost every "it doesn't work" in hobby electronics comes down to one of three things: too much current, the wrong voltage on a pin, or a missing ground. Ohm's law and its friend the power law cover the first two.

Think of a circuit as plumbing. **Voltage** $V$ (volts) is pressure, **current** $I$ (amperes) is flow, and **resistance** $R$ (ohms) is how narrow the pipe is:

$$
V = I\,R \qquad P = V\,I = I^2 R = \frac{V^2}{R}
$$

$P$ is power in watts: how fast a part turns electrical energy into heat (or light, or motion). Every part has a power rating; exceed it and it gets hot, then it gets dead.

**Worked example: an indicator LED on a Pico pin.** The pin outputs 3.3 V. A red LED drops about 2.0 V when lit (its *forward voltage*, from the datasheet), and you want about 10 mA through it. The resistor has to drop the rest:

$$
R = \frac{3.3\ \text{V} - 2.0\ \text{V}}{0.010\ \text{A}} = 130\ \Omega
$$

Round up to the next common value, 150 Ω, which gives $1.3/150 \approx 8.7$ mA. The resistor dissipates $P = 1.3^2/150 \approx 11$ mW, far under a standard quarter-watt (250 mW) resistor's rating. Done.

#### Logic levels: the 5 V vs. 3.3 V trap

The Arduino Uno runs on **5 V logic**. The Raspberry Pi Pico, Pico 2 and full Raspberry Pi run on **3.3 V logic**. Many cheap sensor modules, including the classic HC-SR04, are 5 V parts whose output pins swing to 5 V. Feeding 5 V into an RP2040 pin can damage it. (The newer RP2350 on the Pico 2 is rated 5 V tolerant only under specific conditions in its datasheet; don't rely on that while learning.)

The fix is a **voltage divider**: two resistors that scale a voltage down.

$$
V_{\text{out}} = V_{\text{in}} \,\frac{R_2}{R_1 + R_2}
$$

With $R_1 = 1\ \text{k}\Omega$ from the sensor pin and $R_2 = 2\ \text{k}\Omega$ to ground: $5 \times 2/3 = 3.33$ V. Perfect for a Pico input. (No 2 kΩ? Use two 1 kΩ in series, or 1 kΩ and 1.8 kΩ, which gives 3.2 V.) Going the other way, a 3.3 V output usually drives a 5 V input fine, because most 5 V parts treat anything above about 2.5–3 V as "high"; check the datasheet's $V_{IH}$.

```python
# Quick checks you'll do a hundred times
def divider(vin, r1, r2):
    return vin * r2 / (r1 + r2)

def led_resistor(vsupply, vf, i):
    return (vsupply - vf) / i

print(f"divider: {divider(5, 1000, 2000):.2f} V")
print(f"LED resistor: {led_resistor(3.3, 2.0, 0.010):.0f} ohms")
```
```text
divider: 3.33 V
LED resistor: 130 ohms
```

> **Try It Yourself (5 mins):** A red laser *module* (with its own driver inside) draws 25 mA. Could you power it straight from a Pico GPIO pin, which can supply around 12 mA at most? What would you use instead? (Section 10 has the answer; guess first.)

### 9. Power Supplies, Batteries and Grounds

Your sensor's readings are only as steady as its power. A servo starting up can drag a USB supply down long enough to reset your microcontroller, and that looks exactly like a software crash.

#### Where power comes from

- **USB:** 5 V, typically 500 mA from a laptop port. Fine for a Pico plus sensors; marginal once a servo moves.
- **Bench power supply:** adjustable voltage with a **current limit**, so a wiring mistake lights the "CC" lamp instead of making smoke. The best purchase after a multimeter.
- **Batteries:** AA NiMH packs are forgiving; USB power banks are easiest because their lithium cells are already protected.

#### Lithium battery safety

Lithium-ion and lithium-polymer (LiPo) cells store a lot of energy in a small package, and they release it as fire if abused.

- Charge only with a charger made for that chemistry (a balance charger for multi-cell LiPo packs), on a non-flammable surface, and **never unattended**.
- Never puncture, crush or short a cell. A dropped screwdriver across the terminals is enough.
- A single cell is full at 4.2 V and should not go much below about 3.0 V. Use cells or packs with built-in protection circuits.
- A puffy, swollen pack is done. Stop using it and take it to a battery recycling drop-off; don't throw it in household trash.

For everything in this guide, **a USB power bank is the right portable supply.**

#### Grounds and decoupling

**Ground** is the reference every voltage is measured from. Two boards talking to each other must share a ground wire, or their "3.3 V" and "0 V" mean different things. When you power a servo from a separate 5 V supply (the right move: Section 39), connect that supply's ground to the Pico's ground.

**Decoupling capacitors** are small local reservoirs. A 100 nF ceramic capacitor across the power pins of each module, plus a 100–470 µF electrolytic near the servo, absorbs the current spikes that would otherwise ripple through everything else. If your readings jump every time the servo moves, add capacitors before you touch the code.

> [!CAUTION]
> **Electrolytic capacitors have a polarity.** The stripe marks the negative leg. Reversed, they can bulge, leak or pop. Check twice before you power up.

> **Try It Yourself (5 mins):** Measure your USB port's voltage with a multimeter at a spare USB connector or on a Pico's VBUS pin (pin 40) and GND (pin 38). Note the reading. Later, with a servo moving on the same supply, measure again. A drop below about 4.5 V means it's time for a separate servo supply.

### 10. Transistors as Switches, and Op-Amps

A microcontroller pin can whisper but not shout: a few milliamps at 3.3 V. To switch a laser module, an IR LED array or a relay, you let the pin control a **transistor**, which controls the bigger current. To read a tiny signal from a photodiode or a radar module, you use an **op-amp** to make it bigger.

#### The transistor as a switch

An **NPN bipolar transistor** like the 2N2222 has three legs: collector, base, emitter. A small current into the base lets a larger current flow from collector to emitter. Used as a switch, the load goes between the positive supply and the collector, the emitter goes to ground, and the pin drives the base through a resistor ("low-side switching").

**Worked example: switching a 25 mA laser module from a Pico pin.** The base-emitter junction drops about 0.7 V. For a reliable "fully on" switch, engineers aim for a base current around one tenth of the load current, so 2.5 mA:

$$
R_B = \frac{3.3\ \text{V} - 0.7\ \text{V}}{2.5\ \text{mA}} \approx 1.04\ \text{k}\Omega \;\rightarrow\; 1\ \text{k}\Omega
$$

The pin supplies 2.6 mA; the transistor passes the module's 25 mA. For bigger loads, a **logic-level N-channel MOSFET** (one whose datasheet guarantees it turns fully on at a 2.5–3.3 V gate voltage) does the same job with almost no gate current. Add a 10 kΩ resistor from gate to ground so the load stays off while the microcontroller boots.

```mermaid
flowchart LR
    P["Pico GPIO (3.3 V)"] -->|"1 kΩ"| B["2N2222 base"]
    V["+5 V"] --> L["Laser module (+)"]
    L --> C["2N2222 collector"]
    C --> E["emitter"]
    E --> G["GND (shared)"]
```
*Figure 4. Low-side switching: the pin controls the base, the transistor switches the module's ground.*

#### Op-amps in two circuits

An **operational amplifier** amplifies the difference between its two inputs by an enormous factor, and you tame it with feedback resistors to get the exact gain you want. Two circuits cover most of this guide:

**The non-inverting amplifier**, gain set by two resistors:

$$
G = 1 + \frac{R_f}{R_g}
$$

With $R_f = 100\ \text{k}\Omega$ and $R_g = 1\ \text{k}\Omega$, $G = 101$. A 10 mV radar output becomes about 1 V.

**The comparator** (an op-amp with no feedback, or a dedicated comparator chip like the LM393) outputs high when one input exceeds the other: a clean digital "beam blocked / beam present" from an analog photodiode signal. Add a little positive feedback (**hysteresis**) so it doesn't chatter when the signal hovers at the threshold.

For 3.3 V circuits, choose a **rail-to-rail** op-amp that runs from a single low-voltage supply, such as the MCP6002. Old classics like the LM741 need higher, split supplies and won't swing near the rails.

> **Try It Yourself (5 mins):** You need a gain of 48 from a non-inverting amplifier and have a 2.2 kΩ resistor for $R_g$. Which $R_f$ gets you closest using common values (100 kΩ, 47 kΩ, 120 kΩ)? Compute the actual gain for each. Bandwidth matters too: the MCP6002's gain-bandwidth product is about 1 MHz, so at a gain of 100 what's the highest frequency it amplifies well?

### 11. Photodiodes and Transimpedance Amplifiers

A **photodiode** turns light into current. Every optical receiver in this guide, from the break-beam alarm to the free-space data link, starts with one.

#### How a photodiode works

Light hitting the junction of a diode knocks electrons loose. With the diode connected to the right circuit, those electrons flow as a current proportional to the light power. The conversion factor is the **responsivity** $\mathcal{R}$, in amperes per watt, which depends on wavelength. A silicon photodiode like the BPW34 peaks in the near infrared (around 850–950 nm) and still responds well in red; a responsivity of roughly 0.4 A/W at 650 nm is a reasonable ballpark (check your part's curve).

$$
I_p = \mathcal{R}\,P_{\text{optical}}
$$

Currents are tiny: microamps. A microcontroller can't measure current, only voltage, so we need a circuit that turns current into voltage.

#### The transimpedance amplifier (TIA)

The simplest current-to-voltage converter is a resistor: $V = I R$. But a big resistor straight across a photodiode makes a slow, nonlinear receiver. The professional answer is the **transimpedance amplifier**: an op-amp with its non-inverting (+) input tied to GND, the photodiode's **cathode** on its inverting (−) input and **anode** to GND, and a feedback resistor $R_f$. Light pulls photocurrent $I_p$ out of the (−) node through the photodiode to GND, so the op-amp drives its output positive to supply that current through $R_f$—holding the photodiode near 0 V (so it stays fast and linear) and outputting:

$$
V_{\text{out}} = I_p\,R_f
$$

(If you wire the photodiode backwards on a single-supply op-amp like the MCP6002, it tries to swing negative and stays pinned at 0 V.)

```mermaid
flowchart LR
    L["Laser light"] --> PD["Photodiode (cathode to -, anode to GND)"]
    IN["Op-amp (-) input (with + to GND)"] -->|"Ip pulled out"| PD
    IN --> OA["MCP6002"]
    OA --> O["Vout = +Ip × Rf"]
    O -->|"Ip through Rf || Cf"| IN
    O --> ADC["Pico ADC or comparator"]
```
*Figure 5. Transimpedance amplifier: the feedback resistor sets volts per amp, the small capacitor keeps it stable.*

**Worked example.** A Class 2 beam delivers 0.5 mW onto a BPW34 across your hallway. With $\mathcal{R} = 0.4\ \text{A/W}$:

$$
\begin{aligned}
I_p &= 0.4\ \text{A/W} \times 0.5 \times 10^{-3}\ \text{W} = 200\ \mu\text{A} \\
V_{\text{out}} &= 200\ \mu\text{A} \times 10\ \text{k}\Omega = 2.0\ \text{V}
\end{aligned}
$$

A comfortable signal for a 3.3 V ADC. With a weak LED source at 1 µW you'd need $R_f$ of around 1 MΩ instead.

A small capacitor $C_f$ across $R_f$ prevents oscillation and sets the bandwidth:

$$
f_{-3\text{dB}} \approx \frac{1}{2\pi R_f C_f}
$$

With $R_f = 100\ \text{k}\Omega$ and $C_f = 10\ \text{pF}$, that's about 160 kHz: plenty for a 10 kbit/s data link. Bigger $R_f$ means more gain but less bandwidth: the classic trade-off.

#### Ambient light is your enemy

Room lights and sunlight also make photocurrent, often far more than your signal. Sunlight on a photodiode can swamp everything. Three fixes, in order of power: an **optical filter** (a red or IR filter in front of the diode), a **shade tube** (a short black straw that limits the field of view), and **modulation**: blink your source at a known frequency and only look for that frequency. Mains-powered lights flicker at twice the line frequency (100 or 120 Hz), so modulating at a few kHz and filtering (Section 15) separates you from them. TV remotes modulate their IR at around 38 kHz for exactly this reason.

> **Try It Yourself (5 mins):** Compute the TIA output for 50 µW of light at 0.4 A/W with $R_f = 47\ \text{k}\Omega$. Then compute the bandwidth with $C_f = 22\ \text{pF}$. Would it handle a 115,200 baud serial signal? (A rough rule: you need bandwidth of at least about half the baud rate, preferably more.)

### 12. Meters and Scopes: Seeing What Your Circuit Does

You can't debug what you can't see. A multimeter tells you the steady state; an oscilloscope tells you what happens over time, which for sensors is almost everything.

#### The multimeter, used well

- **Voltage:** probes across two points. First check on any misbehaving board: is it really 3.3 V or 5 V *at the module's pins*?
- **Continuity (beep):** power **off**. Is this wire connected? Are these joints shorted? Worn breadboard contacts show up here.
- **Current:** the meter goes *in series* with the red lead in the current jack. Forgetting to move it back blows the meter's fuse on your next voltage reading.

#### The oscilloscope in four knobs

A scope draws voltage (vertical) against time (horizontal). Four settings make it useful:

1. **Volts per division:** vertical zoom. Set it so your signal fills most of the screen.
2. **Time per division (timebase):** horizontal zoom. For an HC-SR04 echo of a few milliseconds, try 1 ms/div. For a 40 kHz burst, 10–20 µs/div.
3. **Trigger:** tells the scope *when* to start drawing so repeating signals stand still. Trigger on the rising edge of the TRIG pin, and the echo pulse appears in the same place every time.
4. **Probe setting (1x or 10x):** use 10x for most work: less loading of your circuit and more bandwidth. Match the scope's channel setting to the probe's switch.

Even a cheap handheld or USB scope beats guessing. A **logic analyzer** (an inexpensive USB clone works with the open-source sigrok/PulseView software) captures many digital lines at once and decodes I²C and UART, which is magic when a sensor won't talk.

> [!WARNING]
> **Your scope's ground clip is connected to earth ground through its power cord.** Clipping it to anything that isn't your circuit's ground can short that point to earth. With USB- and battery-powered circuits like these, clip ground to your circuit's GND and you're fine. Never probe mains circuits.

> **Try It Yourself (10 mins):** If you have a scope, trigger on an HC-SR04's TRIG pin and look at ECHO while you move your hand. Measure the pulse width with the scope's cursors at two distances and compute each distance with $d = vt/2$. No scope? Use a logic analyzer, or skip ahead: Section 13 measures the same pulse in code.

### 13. Microcontrollers, Timing and Interrupts

A microcontroller is a whole small computer on one chip: CPU, memory, timers, ADC and pins. It runs one program forever, with no operating system getting in the way, which makes its timing predictable. That predictability is why sensors connect to microcontrollers, and microcontrollers connect to laptops.

#### Which board?

| Board | Brain | Logic | Language | Good for |
| :--- | :--- | :--- | :--- | :--- |
| Arduino Uno R3 / R4 | ATmega328P / Renesas RA4M1 | 5 V | C++ (Arduino) | Huge library ecosystem, 5 V modules |
| Raspberry Pi Pico / Pico 2 | RP2040 / RP2350, dual core | 3.3 V | MicroPython or C/C++ | Cheap, fast, PIO for precise timing |
| ESP32 boards | Espressif dual core | 3.3 V | Arduino or MicroPython | Built-in Wi-Fi and Bluetooth |
| Raspberry Pi 4 / 5 | Quad-core Linux computer | 3.3 V | Python, anything | Cameras, heavy processing, not hard real time |

This guide's default is the **Pico with MicroPython**: you type code, it runs immediately, no compile step. Arduino versions appear where they're the more common route (the Pro Enough Guide to C teaches the language underneath). A full Raspberry Pi runs Linux, which is great for a webcam spectrometer or a depth camera, but Linux can pause your program for milliseconds at any time, so it's a poor stopwatch for sonar.

#### Timing: busy-waiting vs. interrupts

To time an echo, you need to know when a pin went high and when it went low. Two ways:

**Busy-wait (polling):** sit in a tight loop watching the pin. MicroPython's `machine.time_pulse_us` does exactly this, in C, so it's accurate to a few microseconds:

```python
from machine import Pin, time_pulse_us
echo = Pin(13, Pin.IN)
t = time_pulse_us(echo, 1, 30000)   # wait for a high pulse, give up after 30 ms
print(t)                             # pulse width in µs, or negative on timeout
```

Simple and accurate, but the CPU does nothing else while it waits.

**Interrupts:** tell the hardware "call this function when the pin changes," and go do something else meanwhile:

```python
from machine import Pin
import time

echo = Pin(13, Pin.IN)
edges = {"rise": 0, "width": -1}

def on_edge(pin):
    now = time.ticks_us()
    if pin.value():                       # rising edge: echo started
        edges["rise"] = now
    else:                                 # falling edge: echo ended
        edges["width"] = time.ticks_diff(now, edges["rise"])

echo.irq(on_edge, Pin.IRQ_RISING | Pin.IRQ_FALLING)
```

Note `time.ticks_diff`: the microsecond counter wraps around, and `ticks_diff` handles the wrap correctly where plain subtraction doesn't. Keep interrupt handlers tiny: no printing, no allocating big objects.

The catch: in MicroPython, interrupt handlers start with some **latency and jitter**, on the order of tens of microseconds. At 0.343 mm/µs round trip that's a few millimetres of noise for sonar, which is acceptable. For laser timing it would be hopeless, which is why the laser does its own timing on-chip.

> [!TIP]
> **Need better timing on a Pico?** The RP2040 and RP2350 have **PIO** (programmable I/O) state machines: tiny co-processors that can count clock cycles on a pin with no CPU involvement. They're the next step when MicroPython's timing isn't enough.

> **Try It Yourself (5 mins):** On a Pico at the REPL, run `import time; a = time.ticks_us(); b = time.ticks_us(); print(time.ticks_diff(b, a))` a few times. That's the overhead of calling the timer from MicroPython. Then estimate: at what overhead would sonar timing error reach 1 cm?

---

## Part 3: Signal Processing for Sensors

### 14. Sampling, ADCs and Aliasing

The physical world is continuous; your code sees a list of numbers. The bridge is the **analog-to-digital converter (ADC)**, which measures a voltage at regular instants and turns each measurement into an integer. Two settings define what you can capture: how *often* you sample, and how *finely* you measure each sample.

#### Resolution: how fine

An $N$-bit ADC splits its reference voltage into $2^N$ steps. The Pico's ADC is 12-bit with a 3.3 V reference, so one step (one **LSB**) is:

$$
\text{LSB} = \frac{3.3\ \text{V}}{2^{12}} = \frac{3.3}{4096} \approx 0.81\ \text{mV}
$$

MicroPython's `ADC.read_u16()` scales every reading to 0–65535 regardless of the true resolution, so convert with `volts = raw * 3.3 / 65535`. Real ADCs are noisier than their bit count suggests; the useful resolution (the **effective number of bits**, ENOB) is usually a few bits lower.

#### Rate: how often, and the Nyquist limit

The **sampling theorem** says that to capture a signal faithfully you must sample at more than twice its highest frequency. Half the sample rate is the **Nyquist frequency**:

$$
f_{\text{Nyquist}} = \frac{f_s}{2}
$$

Anything above the Nyquist frequency doesn't vanish. It **aliases**: it shows up disguised as a lower frequency, and nothing in the samples can tell you it's fake.

![A 9 Hz sine wave drawn in gray with red dots sampling it 10 times per second; a dashed red 1 Hz sine passes through exactly the same dots.](figures/fig_aliasing.svg)

*Figure 6. Aliasing: sampled at 10 Hz, a 9 Hz signal is indistinguishable from a 1 Hz one.*

**Worked example.** You sample a radar module's output at $f_s = 500$ Hz to measure walking speeds. A car passes at 15 m/s, and a 24.125 GHz module produces $f_D = 2 \times 15 \times 24.125\times10^9 / c \approx 2414$ Hz. Aliased frequencies fold back to the distance from the nearest multiple of $f_s$: $2414 - 5 \times 500 = -86$, so it appears at **86 Hz**, which your code reads as someone strolling at about 0.5 m/s. The fix is an **anti-aliasing filter**: an analog low-pass filter before the ADC that removes everything above Nyquist, or simply a higher sample rate.

```python
import numpy as np

def alias(f, fs):
    """Apparent frequency of a tone f sampled at fs."""
    return abs(f - fs * round(f / fs))

c = 299_792_458
fd = 2 * 15 * 24.125e9 / c
print(f"true Doppler {fd:.0f} Hz, appears at {alias(fd, 500):.0f} Hz")
```
```text
true Doppler 2414 Hz, appears at 86 Hz
```

> **Try It Yourself (5 mins):** You want to digitize the raw 40 kHz echo from an ultrasonic transducer. What's the minimum sample rate? The Pico's ADC tops out around 500,000 samples per second shared among its inputs: how many channels could you sample at 100 kHz each? Use `alias()` to find where a 60 kHz tone lands when sampled at 100 kHz.

### 15. Noise, Averaging and Filtering

Every reading is the truth plus noise. You can't remove noise, but you can trade time for it, and you can stop spikes from wrecking your map.

#### Signal-to-noise ratio

**SNR** compares signal power to noise power, usually in decibels. For voltage-like quantities (amplitudes), power goes as amplitude squared, so:

$$
\text{SNR}_{\text{dB}} = 20 \log_{10}\!\left(\frac{A_{\text{signal}}}{A_{\text{noise}}}\right)
$$

#### Averaging: the square-root law

If the noise in each reading is random and independent, averaging $N$ readings shrinks it by $\sqrt{N}$:

$$
\sigma_{\text{avg}} = \frac{\sigma}{\sqrt{N}}
$$

Average 4 readings: half the noise. Average 16: a quarter. Average 100: a tenth, but you waited 100 times as long. This only works on *random* noise. It does nothing for **bias**: a sensor that reads 15 mm long reads 15 mm long on average too. Bias needs calibration (Section 36).

#### Spikes: the median is your friend

Ultrasonic sensors occasionally return garbage: a timeout reads as zero, a stray echo reads as 3 m. A moving average smears a spike across its neighbours. A **median filter** (take the middle value of the last few readings) throws spikes away entirely and keeps edges sharp.

![Noisy distance readings with occasional spikes to 0 and 3000 mm, plus a step from 800 to 1200 mm. The red moving average lurches at each spike; the green median follows the true step cleanly.](figures/fig_filtering.svg)

*Figure 7. A moving average smears spikes; a median filter rejects them.*

#### The exponential moving average

For a running display, the cheapest smoother is the **exponential moving average (EMA)**, a one-line low-pass filter that needs no buffer:

$$
y_n = \alpha\,x_n + (1 - \alpha)\,y_{n-1}
$$

Small $\alpha$ (say 0.1) is smooth but slow; large $\alpha$ (0.5) is quick but jumpy. Here are all three on simulated readings:

```python
import numpy as np
from statistics import median

rng = np.random.default_rng(0)
x = 1000 + rng.normal(0, 20, 50)          # 1 m target, 20 mm noise
x[[10, 30]] = [0, 3000]                   # two classic sonar glitches

ma = np.convolve(x, np.ones(5) / 5, mode="valid")
med = [median(x[i:i + 5]) for i in range(len(x) - 4)]
ema, y = [], x[0]
for v in x:
    y = 0.2 * v + 0.8 * y
    ema.append(y)

print(f"raw std {np.std(x):6.1f} mm")
print(f"moving average worst error {np.max(np.abs(ma - 1000)):6.1f} mm")
print(f"median worst error         {np.max(np.abs(np.array(med) - 1000)):6.1f} mm")
print(f"EMA worst error            {np.max(np.abs(np.array(ema) - 1000)):6.1f} mm")
```
```text
raw std  315.9 mm
moving average worst error  401.6 mm
median worst error           29.2 mm
EMA worst error             395.6 mm
```

The lesson: **median first to kill spikes, then average or EMA to reduce the remaining noise.** For heavier filtering, SciPy's `scipy.signal.butter` and `filtfilt` design proper low-pass and band-pass filters in two lines.

> **Try It Yourself (5 mins):** A sensor has 12 mm of random noise per reading. How many readings must you average to get under 3 mm? Change the code above to use a median of 5 followed by an EMA with $\alpha = 0.3$ and print the worst error.

### 16. The FFT: Seeing Frequencies

Some sensors encode their answer as a frequency: a Doppler radar's tone, a vibrating structure, a modulated beam. The **Fourier transform** turns a signal from "amplitude over time" into "amount of each frequency," and the **fast Fourier transform (FFT)** is the algorithm that does it quickly. Think of it as a prism for signals: in goes the mixed-up waveform, out comes the rainbow of its frequencies.

For $N$ samples taken at rate $f_s$, the FFT gives you frequency **bins** spaced:

$$
\Delta f = \frac{f_s}{N}
$$

So more samples mean finer frequency resolution, but you have to wait longer ($N/f_s$ seconds) to collect them. Before the FFT, multiply the samples by a **window** (Hann is the usual default) so the abrupt start and end of the chunk don't smear energy across bins.

**Worked example: radar speed from an FFT.** Simulate 2,048 samples at 2 kHz of a 24 GHz module's output while someone walks toward it at 1.5 m/s, buried in noise, and find the speed:

```python
import numpy as np

c, f0 = 299_792_458, 24.125e9
fs, n = 2000, 2048
t = np.arange(n) / fs
rng = np.random.default_rng(4)
fd = 2 * 1.5 * f0 / c                                  # 241.4 Hz
x = 0.3 * np.sin(2 * np.pi * fd * t) + rng.normal(0, 0.5, n)

X = np.abs(np.fft.rfft(x * np.hanning(n)))
f = np.fft.rfftfreq(n, 1 / fs)
peak = f[np.argmax(X[1:]) + 1]                         # skip the DC bin
print(f"bin width {fs / n:.2f} Hz, peak at {peak:.1f} Hz")
print(f"speed = {peak * c / (2 * f0):.2f} m/s")
```
```text
bin width 0.98 Hz, peak at 241.2 Hz
speed = 1.50 m/s
```

The time-domain signal looks like pure fuzz; the spectrum shows one clean spike.

![Top: a noisy time-domain signal that looks like random fuzz. Bottom: its spectrum in decibels with a clear peak labeled 241 Hz, corresponding to 1.5 m/s.](figures/fig_doppler_fft.svg)

*Figure 8. A Doppler tone hidden in noise (top) stands out clearly in the FFT (bottom).*

Why does it work so well? The noise is spread over all 1,024 bins, but the tone's energy piles into one or two. That's a processing gain, and it's the same idea as the matched filter in the next section.

> **Try It Yourself (5 mins):** In the code above, change the noise from 0.5 to 2.0. Does the peak still come out right? Now halve `n` to 1024: what's the new bin width, and what speed resolution does that give in m/s?

### 17. Correlation, Matched Filters and Chirps

Here's a sonar problem: a short ping has poor energy (it can't travel far); a long ping has poor resolution (echoes from two nearby objects overlap). Radar engineers solved this decades ago with **pulse compression**, and you can do it in ten lines of Python.

#### Correlation: sliding a template

**Cross-correlation** slides a known template along a received signal and, at each offset, multiplies and sums. When the template lines up with a buried copy of itself, the products all agree in sign and the sum spikes. The **matched filter** is just correlation with the transmitted pulse, and it's mathematically the best linear filter for finding a known shape in random noise.

#### Chirps: long pulses that act short

A **chirp** sweeps its frequency during the pulse, for example from 30 kHz up to 50 kHz in 2 ms. Its autocorrelation is a sharp spike whose width depends on the swept **bandwidth** $B$, not the pulse length. So you get the energy of a long pulse and the resolution of a short one:

$$
\Delta R = \frac{v}{2B}
$$

For sound in air with $B = 20\ \text{kHz}$: $\Delta R = 343/(2 \times 20\,000) \approx 8.6\ \text{mm}$. The processing gain is roughly the **time-bandwidth product** $T B$: here $0.002 \times 20\,000 = 40$, about 16 dB.

```python
import numpy as np
from scipy import signal

fs = 200_000                                     # 200 kHz sampling
t = np.arange(0, 0.002, 1 / fs)                  # 2 ms pulse
pulse = signal.chirp(t, 30_000, t[-1], 50_000) * np.hanning(t.size)

rng = np.random.default_rng(1)
rx = rng.normal(0, 0.6, int(0.03 * fs))          # 30 ms of noise
delay = int(0.0175 * fs)                         # echo at 17.5 ms
rx[delay:delay + pulse.size] += 0.4 * pulse      # weaker than the noise

mf = np.abs(signal.correlate(rx, pulse, mode="valid"))
t_echo = np.argmax(mf) / fs
print(f"echo at {t_echo * 1e3:.2f} ms -> {343 * t_echo / 2:.3f} m")
```
```text
echo at 17.50 ms -> 3.001 m
```

The echo's peak amplitude (0.4) is smaller than the noise's standard deviation (0.6). You couldn't find it by eye or with a threshold. The matched filter finds it to the sample.

![Top: received signal that looks like pure noise, with the hidden echo's location shaded. Bottom: matched filter output with a single sharp peak at 17.5 ms.](figures/fig_chirp_matched.svg)

*Figure 9. A chirp echo below the noise floor (top) becomes an obvious peak after matched filtering (bottom).*

This is how bats, modern fish finders ("CHIRP sonar"), FMCW radar and many LiDARs pull weak echoes out of noise. Section 30 turns it into a real sonar idea.

> **Try It Yourself (8 mins):** Run the code, then raise the noise until the detection fails. Next, replace the chirp with a plain 40 kHz tone of the same length (`np.sin(2*np.pi*40_000*t)`) and compare: at what noise level does each fail? Plot `mf` for both and compare the width of the peaks.

---

## Part 4: Lasers and LiDAR

### 18. How a Laser Works

"Laser" started life as an acronym: **L**ight **A**mplification by **S**timulated **E**mission of **R**adiation. Every word matters, and once you see the three ingredients, every laser from a \$2 diode to a factory cutter makes sense.

#### Ingredient 1: stimulated emission

Atoms (and the electrons in semiconductors) have energy levels. Drop from a higher level to a lower one and the difference comes out as a photon with energy:

$$
E = h f = \frac{h c}{\lambda}
$$

where $h = 6.626\,070\,15 \times 10^{-34}$ J·s (Planck's constant, exact since 2019). Usually that drop happens at a random moment in a random direction: **spontaneous emission**, which is how a light bulb or LED glows. Einstein's 1917 insight was that a passing photon of exactly the right energy can *trigger* the drop early, and the new photon comes out as a perfect copy: same wavelength, same direction, same phase. One photon in, two identical photons out. That's **amplification**.

**Worked example.** What energy gap makes a 650 nm red photon?

$$
E = \frac{(6.626 \times 10^{-34})(2.998 \times 10^{8})}{650 \times 10^{-9}} \approx 3.06 \times 10^{-19}\ \text{J} \approx 1.91\ \text{eV}
$$

(Divide by the electron charge, $1.602\,176\,634 \times 10^{-19}$ C, to convert joules to electronvolts.) That's why red laser diodes need a bit more than 2 V across them to run.

#### Ingredient 2: population inversion

There's a catch. A photon is equally happy to be *absorbed* by an atom in the lower state. Normally most atoms sit in the lower state, so absorption wins and light dies out. To get net amplification you need more atoms in the upper state than the lower: a **population inversion**. You can't get there just by heating things up; you have to **pump** energy in: with a flash lamp (Maiman's ruby), an electric discharge (helium-neon, CO₂), another laser (DPSS, fiber lasers), or an electric current through a semiconductor junction (diode lasers). Practical lasers use clever level schemes (three or four levels) where atoms are pumped high, fall quickly to a long-lived upper laser level, and lase down to a lower level that empties fast, which keeps the inversion going.

#### Ingredient 3: the resonator

A single pass through the gain medium amplifies a little. Put a **mirror** at each end and the light bounces back and forth, amplified on every pass, so the beam builds up enormously. One mirror is slightly transparent (the **output coupler**) and lets a fraction out: that's your beam. Only light travelling exactly along the axis survives many round trips, which is why the output is so directional, and only wavelengths that fit a whole number of half-waves between the mirrors build up, which is why it's so pure in color.

```mermaid
flowchart LR
    P["Pump: current, lamp, discharge"] --> G["Gain medium with population inversion"]
    M1["Rear mirror (≈100%)"] <-->|"light bounces, amplified each pass"| G
    G <--> M2["Output coupler (partly transparent)"]
    M2 --> B["Laser beam: one color, one direction, coherent"]
```
*Figure 10. The three ingredients: pump, gain medium, resonator.*

In a **diode laser**, all of this happens in a chip smaller than a grain of salt: current injected across a p-n junction creates the inversion, and the cleaved ends of the crystal act as the mirrors. That's why diode beams come out wide and elliptical (the emitting stripe is tiny and rectangular) and why every diode module has a small lens in front of it.

> **Try It Yourself (5 mins):** Compute the photon energy in eV for a 405 nm (Blu-ray), 532 nm (green) and 940 nm (infrared ToF) laser. Then: a 1 mW red beam delivers how many photons per second? (Divide power by energy per photon.) Check with `h, c = 6.62607015e-34, 299792458`.

### 19. Laser Types and What Each Is Used For

Five families cover almost every laser you'll meet. The table is the summary; the notes below it are what a builder needs to know.

| Type | Typical wavelengths | How it's pumped | Where you meet it |
| :--- | :--- | :--- | :--- |
| Diode (semiconductor) | 405, 450, 520, 635–650, 780–980, 1310, 1550 nm | Electric current | Pointers, ToF sensors, LiDAR, fiber optics, barcode scanners |
| Helium-neon (HeNe) | 632.8 nm (most common) | High-voltage gas discharge | Classic lab alignment, interferometry, older barcode scanners |
| DPSS (diode-pumped solid state) | 532 nm (green), 1064 nm | Diode laser pumping a crystal | Green pointers, lab lasers, laser shows |
| Fiber | About 1030–1080 nm (ytterbium), 1550 nm (erbium) | Diodes pumping doped optical fiber | Metal cutting and marking, telecom amplifiers |
| CO₂ | 10.6 µm (far infrared) | Gas discharge | Cutting wood and acrylic, engraving, surgery |

**Diode lasers** are the workhorses: cheap, efficient, tiny and driven straight from a current source. Infrared diodes at 850–940 nm drive most ToF sensors and short-range LiDAR; 905 nm and 1550 nm dominate automotive LiDAR. Be aware that blue (around 450 nm) diodes are also sold at multi-watt power for hobby engravers: those are **Class 4** and outside this guide.

**HeNe lasers** give a stable, highly coherent red beam, loved for interferometry. The hazard is the **power supply**: several kilovolts to start, over a thousand volts to run, and it can hold a charge after unplugging. Use one only as a closed, working unit; never open the supply or head, and leave repairs to someone trained in high-voltage work.

**DPSS green lasers** are a three-step trick: an 808 nm infrared diode pumps a neodymium-doped crystal that lases at 1064 nm, and a nonlinear crystal doubles that frequency to 532 nm green. Cheap ones often skip the filter that blocks leftover infrared, so they emit invisible beams you can't see or blink at. That's a big reason green pointers measured so far over their labels in the NIST study.

**Fiber and CO₂ lasers** are industrial tools at tens to thousands of watts. A desktop CO₂ cutter is an enclosed Class 4 machine: invisible beam, fire risk, and toxic fumes from some materials (makerspaces ban PVC). Use them only after makerspace training, with every interlock working.

> [!CAUTION]
> **Don't harvest laser diodes from DVD burners or old projectors.** The diodes inside are often hundreds of milliwatts (Class 3B) or more and come with no labels, no driver protection and no safety features. They're a classic way for hobbyists to hurt their eyes.

> **Try It Yourself (4 mins):** For each wavelength in the table, decide: visible or invisible? Then explain in one sentence why an *invisible* laser is more dangerous than a visible one at the same power. (Hint: what does your eye do when a bright visible light hits it?)

### 20. Beam Optics: Collimation, Divergence and Gaussian Beams

A laser beam looks like a perfect line, but every beam spreads. How much it spreads decides your spot size across the room, how much light hits your photodiode, and how much reaches someone's eye.

#### Collimation

A bare laser diode's light fans out at tens of degrees. A **collimating lens** placed one focal length from the emitter bends the fan into a nearly parallel beam. Turning that lens on a cheap module (they're often threaded) changes the focus: screw it one way and the beam converges to a point then spreads; screw it the other and the beam spreads immediately. Somewhere in between, it stays tight across the room.

#### The Gaussian beam

An ideal laser beam has a bell-shaped (**Gaussian**) intensity profile. Its radius $w$ (where intensity falls to $1/e^2 \approx 13.5\%$ of the center) is smallest at the **waist** $w_0$, and grows with distance $z$:

$$
w(z) = w_0 \sqrt{1 + \left(\frac{z}{z_R}\right)^2},
\qquad z_R = \frac{\pi w_0^2}{\lambda}
$$

$z_R$, the **Rayleigh range**, is how far the beam stays roughly the size of its waist. Far beyond it, the beam spreads at a constant half-angle:

$$
\theta \approx \frac{\lambda}{\pi w_0}
$$

![A laser beam envelope narrowest at the center (the waist) and widening on both sides, with the Rayleigh range shaded around the waist and dotted lines showing the far-field divergence angle.](figures/fig_gaussian_beam.svg)

*Figure 11. A Gaussian beam: narrowest at the waist, roughly constant within the Rayleigh range, then spreading at a fixed angle.*

The surprising part: **a wider waist spreads less.** Small beams diverge fast; to keep a beam tight over a long distance, you first expand it (that's what a beam expander or a telescope does).

**Worked example.** A 650 nm module with a 0.5 mm waist radius:

$$
\begin{aligned}
z_R &= \frac{\pi (0.5 \times 10^{-3})^2}{650 \times 10^{-9}} \approx 1.21\ \text{m} \\
\theta &= \frac{650 \times 10^{-9}}{\pi \times 0.5 \times 10^{-3}} \approx 0.41\ \text{mrad}
\end{aligned}
$$

```python
import numpy as np
lam, w0 = 650e-9, 0.5e-3
zR = np.pi * w0**2 / lam
theta = lam / (np.pi * w0)
for z in (1, 10, 100):
    w = w0 * np.sqrt(1 + (z / zR)**2)
    print(f"z = {z:4d} m: spot diameter {2 * w * 1e3:6.1f} mm")
print(f"Rayleigh range {zR:.2f} m, half-angle {theta * 1e3:.2f} mrad")
```
```text
z =    1 m: spot diameter    1.3 mm
z =   10 m: spot diameter    8.3 mm
z =  100 m: spot diameter   82.8 mm
Rayleigh range 1.21 m, half-angle 0.41 mrad
```

Real diode modules diverge more than this ideal (by a "beam quality" factor $M^2$) and have oval spots, but the lesson holds: across a room a spot stays millimetres wide, which makes it both useful for sensing and dangerous for eyes, and at 100 m it's still only centimetres, which is why a pointer can flash-blind a pilot.

> **Try It Yourself (5 mins):** Rerun the code for a 940 nm beam with a 0.2 mm waist. How big is the spot at 4 m (the VL53L1X's maximum range)? Now compare: why do ToF sensors like the VL53L1X deliberately use a wide, diverging beam instead? (Think about eye safety and about hitting the target at all.)

### 21. Laser Classes and Safety in Depth

Every laser product sold legally carries a **class** that tells you how much harm it can do. The international standard is **IEC 60825-1**; the US uses FDA rules (21 CFR 1040.10) with older Roman-numeral classes but accepts IEC classification. Learn this table before you buy anything.

| Class | Rough limit (continuous visible) | What it means | In this guide |
| :--- | :--- | :--- | :--- |
| 1 | Very low, or fully enclosed | Safe in all normal use, even with optics. Many contain a powerful laser fully enclosed (printers, DVD drives). | Yes (VL53L1X) |
| 1M | Like Class 1 for the naked eye | Hazardous if viewed through binoculars or a magnifier (wide or diverging beams). | Yes, no optics |
| 2 | Visible only, ≤ 1 mW | Safe for an accidental glance: the blink and turn-away response (about 0.25 s) protects you. Don't stare. | Yes (default) |
| 2M | Visible, like Class 2 for the naked eye | Hazardous through optics. | With care |
| 3R | Visible ≤ 5 mW (5× Class 2); invisible up to 5× Class 1 | Low risk, but direct viewing of the beam can injure; invisible 3R gives no blink reflex. US "IIIa" (visible). | Visible only, with precautions |
| 3B | Up to 500 mW | Direct beam is an eye hazard instantly; diffuse reflections usually safe. | Never built |
| 4 | Above 500 mW | Direct *and* diffuse reflections hazardous; skin burns; fire. | Never built |

The idea behind these limits is the **maximum permissible exposure (MPE)**: the most light the eye or skin can take, for a given wavelength and exposure time, without injury. Class 2's 1 mW limit comes from assuming your blink reflex limits exposure to about a quarter-second. That reflex only works for **visible** light, and studies show many people don't reliably blink anyway, so treat Class 2 as "safe for an accident," not "safe to look into."

```mermaid
flowchart TD
    A["Have a laser for a project?"] --> B{"Labeled class?"}
    B -->|"No label or 'high power'"| X["Don't use it in this guide"]
    B -->|"1 or 1M"| OK1["Use freely; no magnifying optics with 1M"]
    B -->|"2 or 2M"| OK2["Use; beams below eye level, never at people"]
    B -->|"3R (visible ≤ 5 mW)"| C{"Can you follow every 3R precaution?"}
    C -->|"Yes"| OK3["Use with precautions below"]
    C -->|"No"| X
    B -->|"3R (invisible), 3B or 4"| X
```
*Figure 12. Can I use this laser in a project from this guide?*

#### Rules for every beam

1. **Never aim at people, animals, vehicles or aircraft**, and never at windows that face outside. In the US, aiming a laser at an aircraft violates federal law (18 U.S.C. § 39A) and carries prison time and large fines; many other countries have similar laws. Pilots report thousands of laser strikes a year.
2. **Keep beams horizontal and below eye level** (seated and standing), and **terminate** every beam on a matte, non-reflective block (a piece of black-painted wood or anodized metal).
3. **Remove watches, rings and shiny tools** when aligning; a stray reflection is the most common lab injury.
4. **Know where every reflection goes.** Glass, beamsplitters and mirrors make extra beams; find them with a white card, never with your eye.
5. **Turn the laser off** when adjusting optics, and use the lowest power that works.
6. **Tell everyone in the room** before you switch on.

#### Extra precautions for Class 3R

Use visible Class 3R (≤ 5 mW) only when a project truly needs it (a longer outdoor run of your own data link, for example), and then: work in a controlled space where nobody can walk into the beam path; mount the laser so it **can't** point upward or toward a door; add a key or switch you control; enclose the beam path in a tube where practical; and post a sign. If you can't do all of that, use a Class 2 module.

#### Glasses, meters and pointer lies

**Laser safety eyewear** is rated by **optical density (OD)** *at specific wavelengths*: OD 4 at 650 nm cuts 650 nm light by $10^4$. Glasses for 532 nm do nothing at 650 nm, and tinted "laser enhancement glasses" sold for viewing beams are not protection at all. For Class 2 work you don't need eyewear; you need good habits. Proper eyewear matters for 3B/4, which this guide doesn't build.

If you want to know what a module really emits, a **laser power meter** is the honest answer; failing that, buy modules from vendors who state the class and power, and assume an unlabeled pointer is over its claim, because the NIST testing in Section 2 showed most green ones were.

> [!WARNING]
> **Kids and laser pointers.** If you're sharing this guide with younger students, supervise any laser use, and don't let anyone "test" a laser by looking into it. A fraction of a second can cause a permanent blind spot.

> **Try It Yourself (5 mins):** Classify these by the table: (a) a 0.8 mW 650 nm module; (b) a 4 mW 635 nm module; (c) a 940 nm VCSEL in a sealed ToF sensor labeled Class 1; (d) an unlabeled green "5 mW" pointer from a marketplace. For each, write one sentence about how you'd use it, or why you wouldn't.

### 22. Project: A Break-Beam Alarm for Your Own Door

The classic first laser project: a beam across a doorway onto a photodiode, and a buzzer when something interrupts it. It's for **your own room's door**, mounted low, and it teaches the most important trick in optical sensing: separating your signal from ambient light.

#### Design choices

- **Source:** a labeled **Class 2** (≤ 1 mW) 650 nm module, switched by a 2N2222 (Section 10). Even more eye-safe and very robust: an infrared LED blinking at 38 kHz aimed at a TV-remote receiver module (TSOP38238-style), which does the filtering for you.
- **Height:** about 10 cm above the floor (ankle height). That keeps the beam far below anyone's eyes, and pets walking through are the worst case, not faces.
- **Receiver:** a BPW34 photodiode in a short black tube (a drinking straw painted black works) feeding a TIA (Section 11) into the Pico's ADC.
- **Ambient rejection:** blink the laser and measure *on minus off*. Room light is in both readings and cancels; only the laser survives. This is called **synchronous detection**.

| From | To | Note |
| :--- | :--- | :--- |
| Pico GP15 | 1 kΩ → 2N2222 base | Laser on/off |
| Laser module + / − | 5 V (VBUS) / 2N2222 collector | Emitter to GND |
| TIA output | Pico GP26 (ADC0) | $R_f$ = 10–100 kΩ to taste |
| Pico GP16 | Piezo buzzer (+) | Buzzer − to GND |

```python
# break_beam.py: MicroPython on a Pico. Your own door only.
from machine import Pin, ADC
import time

laser = Pin(15, Pin.OUT)
pd = ADC(26)
buzzer = Pin(16, Pin.OUT)

def beam_level(n=8):
    """Average of (laser on - laser off): ambient light cancels out."""
    total = 0
    for _ in range(n):
        laser.value(1); time.sleep_us(300); on = pd.read_u16()
        laser.value(0); time.sleep_us(300); off = pd.read_u16()
        total += on - off
    return total // n

baseline = sum(beam_level() for _ in range(20)) // 20
print("baseline", baseline)
blocked = 0
while True:
    level = beam_level()
    blocked = blocked + 1 if level < baseline // 2 else 0
    buzzer.value(1 if blocked >= 3 else 0)   # 3 in a row: ignore flickers
    time.sleep_ms(20)
```

The "three in a row" rule is a cheap **debounce**: one noisy reading shouldn't trip the alarm. If the baseline is near zero, your beam isn't hitting the photodiode; align with the laser off first using the visible spot at low power, or by aiming the tube at the module.

> **Try It Yourself (10 mins):** Before building, predict: with room lights switched on and off, what happens to `on` and `off` separately, and to `on - off`? Build it (or just the photodiode half with a flashlight as the source) and print all three to check. Then add a log line with `time.time()` each time the alarm trips.

### 23. Project: Time-of-Flight Ranging With the VL53L1X

The **VL53L1X** is a laser rangefinder on a chip a few millimetres long, and it's the laser half of the Part 6 scanner. It's **Class 1**: its 940 nm infrared emitter is eye-safe in all normal use.

#### How it measures picoseconds

Section 4 showed that 1 mm of range is 6.7 ps of round trip. The chip doesn't time one pulse with a stopwatch. Its **VCSEL** (vertical-cavity surface-emitting laser) fires a very large number of short pulses, and a grid of **SPADs** (single-photon avalanche diodes, so sensitive they register individual photons) records when photons come back. The chip builds a **histogram** of arrival times over many pulses and finds the peak. Ambient photons arrive at random times and spread flat across the histogram; your echo stacks up in one bin. It's the averaging idea from Section 15 done in silicon.

#### What it can and can't do

- Range up to about 4 m indoors on a light target in "long" mode; less in sunlight or on dark surfaces. "Short" mode reaches about 1.3 m but tolerates ambient light better.
- A wide-ish **field of view** (about 27°), which you can narrow by selecting a smaller **region of interest** on the SPAD grid at the cost of signal.
- A **timing budget** you set (tens of milliseconds is typical): longer budget, less noise, slower readings.
- I²C interface at address 0x29. To use several on one bus, hold all but one in reset with their XSHUT pins and change addresses one at a time.
- Mostly sees **through clear glass**, and a dusty or badly fitted cover window reflects light straight back into the sensor (**crosstalk**), giving short, wrong readings.

| VL53L1X breakout pin | Pico pin | Note |
| :--- | :--- | :--- |
| VIN | 3V3 (pin 36) | Most breakouts also accept 5 V; check yours |
| GND | GND | |
| SDA | GP4 (I2C0 SDA) | Breakouts usually include pull-ups |
| SCL | GP5 (I2C0 SCL) | |
| XSHUT | leave unconnected | Only needed for multiple sensors |

MicroPython doesn't ship a driver, so copy a community one to the board. The Part 6 code uses `vl53l1x.py` from the MIT-licensed `drakxtwo/vl53l1x_pico` project on GitHub (`mpremote cp vl53l1x.py :`); its `read()` method returns millimetres. Other drivers name things differently, so read their README.

```python
# tof_test.py: print a median of 5 readings, five times a second
from machine import I2C, Pin
from vl53l1x import VL53L1X
import time

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400000)
print("I2C devices:", [hex(a) for a in i2c.scan()])   # expect ['0x29']
tof = VL53L1X(i2c)
while True:
    r = sorted(tof.read() for _ in range(5))
    print(r[2], "mm")
    time.sleep_ms(200)
```

If `i2c.scan()` prints an empty list, the problem is wiring or power, not code: check SDA/SCL aren't swapped and that the breakout's power LED is on. On Arduino, Pololu's `VL53L1X` library exposes distance mode, timing budget and a per-reading status code, which is the better choice if you want those knobs (Section 34).

> **Try It Yourself (10 mins):** Point the sensor at a white wall, then a black T-shirt, then a window, each at 1 m measured with a tape. Record the median and the spread (max − min) of 20 readings for each. Which surface is noisiest? What does the window reading tell you?

### 24. Project: A Webcam Diffraction-Grating Spectrometer

A spectrometer splits light into its colors and measures how much of each. With a diffraction grating, a box and a webcam, you can see the fingerprint lines of mercury in a fluorescent lamp and measure your laser's wavelength to within a few nanometres.

#### The grating equation

A grating is thousands of parallel lines per millimetre. Light from each line interferes, and constructive interference happens only at angles where the path difference is a whole number $m$ of wavelengths:

$$
d \sin\theta = m\,\lambda
$$

where $d$ is the line spacing. **Worked example:** a 1000 lines/mm grating has $d = 1\ \mu\text{m}$. Green 546.1 nm light in first order ($m = 1$) leaves at $\sin\theta = 0.5461$, so $\theta \approx 33.1°$; red 650 nm leaves at about $40.5°$. Different colors, different angles: a rainbow you can photograph.

#### The build

1. A light-tight box (a cereal box works) with a **slit** at one end: two razor blades or pieces of aluminium tape about 0.2 mm apart. Narrower slit, sharper lines, less light.
2. The **grating** taped over the webcam (or phone camera) lens at the other end, angled at roughly the first-order angle so the spectrum lands in the middle of the image.
3. Point the slit at a light source: a fluorescent lamp (compact fluorescents and tubes contain mercury lines), daylight off a white wall, an LED bulb. Never point it at the sun.
4. To measure a laser, shine your Class 2 module onto **white paper** and point the slit at the spot. Never put a beam directly into the slit or the camera.

#### Calibrating pixels to nanometres

The camera gives you brightness along a row of pixels. You need to know which wavelength each pixel is. Fluorescent lamps give free reference lines: mercury at 435.8 nm (blue) and 546.1 nm (bright green), and a europium phosphor line near 611.6 nm (orange-red). Find their pixel positions, fit a curve, and read off unknown lines. Here's the method on a simulated row (for a real photo, use `row = plt.imread("spectrum.png")[y].mean(axis=1)` with `y` the row through the spectrum):

```python
import numpy as np
from scipy.signal import find_peaks

# Fake a spectrum row: 640 pixels, unknown mapping, a CFL's lines + a red laser
px = np.arange(640)
true_nm = 360 + 0.52 * px + 0.00004 * px**2      # what the hardware actually does
row = np.zeros_like(px, dtype=float)
for nm, height in [(435.8, 0.5), (487.7, 0.3), (546.1, 1.0), (611.6, 0.8), (650.0, 0.6)]:
    row += height * np.exp(-0.5 * ((true_nm - nm) / 1.5) ** 2)
row += np.random.default_rng(0).normal(0, 0.02, px.size)

peaks, _ = find_peaks(row, height=0.2, distance=10)
print("peaks at pixels:", peaks)

# Calibrate with two lines you can identify: mercury blue 435.8 and green 546.1
p_blue, p_green = peaks[0], peaks[2]
slope = (546.1 - 435.8) / (p_green - p_blue)
nm = 435.8 + slope * (px - p_blue)
print(f"{slope:.3f} nm per pixel")
print("last peak (the laser) reads", round(nm[peaks[-1]], 1), "nm")

# Better: three known lines (add europium red 611.6) and a quadratic fit
coef = np.polyfit(peaks[[0, 2, 3]], [435.8, 546.1, 611.6], 2)
print("with a 3-line quadratic fit:", round(np.polyval(coef, peaks[-1]), 1), "nm")
```
```text
peaks at pixels: [144 240 348 467 535]
0.541 nm per pixel
last peak (the laser) reads 647.2 nm
with a 3-line quadratic fit: 649.4 nm
```

Notice the lesson hiding in the output: the two-point straight-line calibration is off by almost 3 nm because the real mapping is slightly curved (the grating equation has a sine in it). More reference points and the right model fix it. That's calibration in one example, and Section 36 does the same thing for distance.

> **Try It Yourself (15 mins):** Build the box, photograph a fluorescent lamp and find the green 546 nm line (it's usually the brightest). If you only have LED lighting, photograph daylight on paper and look for dark absorption lines instead. Then measure your Class 2 module's wavelength off white paper: is it closer to 635, 650 or 660 nm?

### 25. Project: A Michelson Interferometer With a Low-Power Diode

An interferometer measures distance changes smaller than a wavelength using nothing but a laser, a beamsplitter and two mirrors. Albert Michelson's design is the ancestor of the instruments that detected gravitational waves, and a tabletop version will show you your table expanding when you touch it.

#### How it works

A **beamsplitter** sends half the beam down each of two arms. Each arm ends in a mirror that sends the light back; the beamsplitter recombines them onto a screen. If the two round trips differ by a whole number of wavelengths, they add (bright); by a half-wavelength, they cancel (dark). Moving one mirror by $\lambda/2$ changes its round trip by a full $\lambda$, so the pattern goes through one complete bright–dark–bright cycle. Count $N$ fringes passing and the mirror moved:

$$
\Delta d = \frac{N\,\lambda}{2}
$$

**Worked example.** A 100 mm aluminium rod (expansion coefficient about $23 \times 10^{-6}$ per °C) holds one mirror. Warm it by 1 °C: it grows $100\ \text{mm} \times 23\times10^{-6} = 2.3\ \mu\text{m}$. With a 650 nm laser that's $N = 2 \times 2.3 / 0.65 \approx 7$ fringes. Your hand's warmth is measurable.

#### The build

- A heavy, stiff base (a thick cutting board on a folded towel to damp vibration) at table height.
- A **Class 2** 650 nm module, a small plate or cube beamsplitter, two small front-surface mirrors on adjustable mounts (3D-printed or bolts with springs), and a short-focal-length **diverging lens** (−10 to −25 mm) in front of the screen to spread the fringes so you can see them.
- **Keep the two arms equal in length to within a few millimetres.** Cheap diode lasers often have short coherence lengths (Section 5), and fringes vanish when the arm difference exceeds it.
- Align by getting the two return spots to overlap on the screen (use a card, not your eye), then make tiny adjustments until fringes appear.

**Safety:** the beamsplitter makes extra beams and back-reflections. Keep the whole setup below eye level, terminate the straight-through and stray beams on black card, and switch off while adjusting mirrors close to your face. The diverging lens is your friend: spread light is much less intense.

To count fringes automatically, put a photodiode (Section 11) in the fringe pattern behind a pinhole and count bright–dark cycles on a Pico, with the median-filter tricks from Section 15 to ignore vibration.

> **Try It Yourself (10 mins):** Before building: how many fringes pass if a mirror moves 1 µm with a 650 nm laser? With a 532 nm one? Then: if your interferometer shows fringes drifting steadily when nobody touches it, list three things that could be expanding, moving or changing.

### 26. Project: A Free-Space Optical Data Link

Fiber-optic internet sends data as blinking light inside glass. You can do the same through the air in your room: a Pico's serial port blinks a laser, a photodiode across the room turns the blinks back into bytes. It's called **free-space optical** communication, and it teaches modulation, bandwidth and why the bit rate has limits.

#### On-off keying with a UART

A **UART** (the serial port behind `print` over USB) sends bytes as a sequence of high and low bits at a fixed **baud rate**. Its idle state is high. Wire the laser so **high = light on**, and the link idles with the beam on, which also makes it easy to align. The receiver is the TIA from Section 11 followed by a comparator (Section 10) that turns "lots of light / little light" into a clean 3.3 V / 0 V logic signal for a second UART.

| Transmitter Pico | Receiver Pico |
| :--- | :--- |
| GP8 (UART1 TX) → 1 kΩ → 2N2222 → Class 2 laser module | Photodiode → TIA → comparator → GP9 (UART1 RX) |
| Laser aimed across the room, below eye level | Photodiode in a black tube, aimed at the laser |

```python
# fso_tx.py: transmitter Pico
from machine import UART, Pin
import time
uart = UART(1, baudrate=9600, tx=Pin(8), rx=Pin(9))
n = 0
while True:
    uart.write("hello {}\n".format(n))
    n += 1
    time.sleep(1)
```

```python
# fso_rx.py: receiver Pico (print what arrives)
from machine import UART, Pin
uart = UART(1, baudrate=9600, tx=Pin(8), rx=Pin(9))
while True:
    line = uart.readline()
    if line:
        print(line)
```

#### Why the bit rate tops out

At 9600 baud each bit lasts about 104 µs: easy. Push the baud rate up and three limits appear: the laser module's driver turning on and off slowly, the TIA's bandwidth (Section 11's $1/2\pi R_f C_f$), and the comparator's speed. When the edges get too slow, bits smear into their neighbours and you see garbage characters. A scope on the comparator output shows exactly when that starts. Raising $R_f$ for more sensitivity costs bandwidth, the classic trade-off again.

Keep the link inside your own room. Don't send beams out of windows, across streets or toward neighbours, and if a longer run needs Class 3R, follow every precaution in Section 21 or use an infrared LED with a lens instead.

> **Try It Yourself (10 mins):** Calculate the bit time at 9600, 115200 and 1,000,000 baud. With $R_f = 100\ \text{k}\Omega$ and $C_f = 10\ \text{pF}$, which rates should work? Build the link (one Pico can do both ends with a mirror) and find the real limit. Then wave your hand through the beam and watch the errors.

### 27. LiDAR Principles: Pulsed, Phase-Shift and FMCW

**LiDAR** (light detection and ranging) is laser rangefinding repeated many thousands of times per second in different directions, producing a 3D **point cloud**. There are three ways to measure each range and several ways to steer the beam.

#### Three ways to measure range

**Pulsed time of flight:** fire a short pulse, time the echo: $R = c\,t/2$. Simple and long-range; precision depends on timing electronics. Most spinning and automotive LiDARs work this way.

**Phase shift (amplitude-modulated continuous wave):** modulate the beam's brightness at frequency $f_m$ and compare the phase $\varphi$ of the returning modulation to the outgoing one:

$$
R = \frac{c\,\varphi}{4\pi f_m},
\qquad R_{\text{ambiguous}} = \frac{c}{2 f_m}
$$

With $f_m = 10\ \text{MHz}$ and $\varphi = 1.2$ rad, $R = (2.998\times10^8 \times 1.2)/(4\pi \times 10^7) \approx 2.86$ m. But phase repeats every $2\pi$, so a target at 2.86 m and one at $2.86 + 15.0$ m look the same: the **ambiguity range** is 15 m. Real devices use two modulation frequencies to resolve it. Laser tape measures and many indoor depth cameras work this way.

**FMCW (frequency-modulated continuous wave):** sweep the laser's optical frequency in a ramp of bandwidth $B$ over time $T$, mix the echo with the outgoing light, and the delay appears as a **beat frequency** $f_b$:

$$
R = \frac{c\,T\,f_b}{2B}
$$

![Frequency versus time: a blue triangular sweep for the transmitted signal and a red dashed copy shifted right by the delay tau; the vertical gap between them is the beat frequency.](figures/fig_fmcw.svg)

*Figure 13. FMCW: the echo is a delayed copy of the sweep, so at any instant it differs from the transmitted frequency by a beat proportional to range.*

With $B = 1$ GHz, $T = 10\ \mu\text{s}$ and $f_b = 2$ MHz, $R \approx 3.0$ m. FMCW also measures each point's velocity directly through Doppler (Section 5), and it rejects sunlight and other LiDARs well, which is why it's an active area for cars. It's the same math as the FMCW radar modules people use for presence detection.

#### Steering the beam

- **Mechanical spinning:** a rangefinder on a motor, like the puck on top of a robot vacuum, sweeps a 2D slice; stacks of lasers at different tilts make 3D. Our Part 6 servo scanner is the slow, cheap cousin.
- **MEMS mirrors:** a tiny tilting mirror on a chip scans the beam with no big moving parts.
- **Flash LiDAR:** light the whole scene at once and use an image sensor where every pixel is a ToF receiver. No moving parts; shorter range. Phone depth sensors and multi-zone ToF chips are in this family.
- **Optical phased arrays:** steer by controlling the phase of light across many emitters, the optical version of Section 31's beamforming.

#### Point clouds

Each measurement is a range $r$ plus the beam's direction (azimuth $\phi$, elevation $\theta$); $x = r\cos\theta\cos\phi$, $y = r\cos\theta\sin\phi$, $z = r\sin\theta$ turns it into a point, and millions make a cloud. Common file formats are PLY, PCD and LAS, and **CloudCompare** (desktop) or **Open3D** (Python) display and process them.

Eye safety drives LiDAR design too: 1550 nm light is absorbed before it reaches the retina, so 1550 nm systems can legally use more power than 905 nm ones while staying Class 1.

> **Try It Yourself (5 mins):** A phase-shift rangefinder uses $f_m = 50$ MHz. What's its ambiguity range? If it measures $\varphi = 3.0$ rad, list the first three possible distances. Then compute an FMCW range for $B = 500$ MHz, $T = 20\ \mu\text{s}$, $f_b = 1$ MHz.

---

## Part 5: Sonar, Ultrasound, Radar and Friends

### 28. Ultrasonic Transducers and the HC-SR04, Inside Out

The HC-SR04 is probably the most-built sensor in hobby electronics. Knowing what happens inside it explains every strange reading it gives you.

#### Piezo transducers

The two silver cans on the board are **piezoelectric transducers**: ceramic discs that flex when you apply a voltage and produce a voltage when flexed (Langevin's trick from Section 1). Each is built to **resonate** at 40 kHz, like a tuning fork, so it's loud and sensitive at 40 kHz and nearly deaf elsewhere. That resonance has a downside: after the burst, the transmitter keeps **ringing** for a while, and the receiver can't hear faint echoes until it settles. That's the **blind zone**, about 2 cm on the HC-SR04, and 20–25 cm on single-transducer waterproof modules like the JSN-SR04T, where one can both transmits and listens.

#### What one measurement looks like

```mermaid
sequenceDiagram
    participant M as Microcontroller
    participant S as HC-SR04
    participant W as Wall
    M->>S: TRIG high for 10 µs
    S->>W: 8 cycles of 40 kHz sound
    S->>M: ECHO goes high
    W-->>S: Echo returns
    S->>M: ECHO goes low
    Note over M: pulse width t gives d = v t / 2
```
*Figure 14. One HC-SR04 measurement: the ECHO pin's high time is the round trip.*

![Timing diagram: a short TRIG pulse, then an eight-cycle 40 kHz burst, then a long ECHO high pulse whose width is the round-trip time.](figures/fig_hcsr04_timing.svg)

*Figure 15. HC-SR04 timing. The ECHO pulse width is what your code measures.*

The datasheet gives a range of about 2 cm to 4 m, a beam of roughly 15° (in practice the sensitive cone is wider and lumpy), and asks for at least 60 ms between pings so the last ping's echoes die out. Wait less and you'll measure an old echo from a far wall.

#### Speed of sound and temperature

Sound speed in air depends mostly on temperature. A good linear approximation for dry air, with $T$ in °C:

$$
v \approx 331.3 + 0.606\,T\ \ \text{m/s}
$$

Humidity adds a fraction of a percent. **Worked example:** code that assumes the 20 °C formula value ($v \approx 343.4$ m/s) running in a 30 °C room, where $v \approx 349.5$ m/s, measures a wall truly at 3.000 m as

$$
d_{\text{read}} = 3.000 \times \frac{343.4}{349.5} \approx 2.948\ \text{m}
$$

That's 5 cm short, a bigger error than the sensor's noise. In a 0 °C garage it reads long by about 3.6%. Measuring the air temperature fixes it (Section 38).

Section 34's firmware sends the raw echo time so the laptop can apply exactly this correction.

> **Try It Yourself (5 mins):** Compute the reading error at 3 m for a sensor assuming 343 m/s in a 5 °C basement. Then, if your HC-SR04 is wired up, measure a wall at a taped 1.5 m and compute the speed of sound from the pulse width. How close is it to the formula for your room's temperature?

### 29. Underwater Sonar and Fish-Finder Principles

Water is where sonar was born, and it's still where sonar shines: light dies within metres in murky water, but sound carries for kilometres.

#### What changes underwater

- **Speed:** about 1,480 m/s in fresh water and about 1,500 m/s in sea water (it varies with temperature, salinity and depth). Echo times are about 4.3 times shorter than in air.
- **Wavelength:** at the same frequency, about 4.3 times longer. Boat sonars commonly use tens to hundreds of kHz.
- **Coupling:** water's acoustic impedance is about 3,600 times air's, so an air transducer pushes almost nothing into water (Section 6's mismatch again). Underwater transducers are built for the job.

> [!IMPORTANT]
> **The JSN-SR04T is waterproof, not underwater.** Its sealed probe survives rain and splashes in a water tank lid looking down at the surface, which is its best hobby use: water-level gauging. Submerged, it isn't designed to work, and community tests mostly agree it doesn't. For real underwater ranging, buy a purpose-built echosounder module, such as Blue Robotics' Ping2 (115 kHz, a 25° beam, ranges up to roughly 100 m in good conditions, with a serial interface and a Python library).

#### How a fish finder works

A fish finder is a downward echosounder with a nice display. It pings, records the echo strength against time (an **A-scan**), converts time to depth with the speed of sound, and draws each ping as one vertical column of color, scrolling sideways over time: a **waterfall**. The bottom is a strong continuous band; fish are small bright marks in the water column. Because the beam is a cone, a fish swimming through it is first seen off to the side (farther away), then directly below (closest), then off to the side again, which draws the classic **fish arch**. Modern units sweep frequency (**CHIRP**) and apply the matched filter from Section 17 for finer depth detail.

**Worked example.** An echo arrives 26.7 ms after the ping in a freshwater lake. Depth $= 1480 \times 0.0267 / 2 \approx 19.8$ m. The same time in air would mean 4.6 m.

#### Being a good neighbour underwater

Hobby echosounders are low power, but sound travels far underwater and marine mammals and fish rely on hearing. Transmit only when you're measuring, don't run high-power transducers near wildlife, and check local rules: some protected areas, marinas and research zones restrict active sonar.

> **Try It Yourself (5 mins):** A 200 kHz transducer has a 20° cone (full angle). How wide is the circle it covers on a lake bottom 10 m down? A fish at 6 m depth swims straight under the boat: what range does the sonar report as it enters the cone, and when it's directly below?

### 30. Chirp Sonar and Matched Filtering in Practice

The HC-SR04 hides its signal behind a single ECHO pin: a threshold inside the module decides when the echo "arrived." You get one number per ping and no way to tell two overlapping echoes apart. To do better, you need the **raw waveform**, and then Section 17's matched filter.

#### A chirp sonar you can build

The idea, in increasing difficulty:

1. **Audible, with a laptop:** play a short chirp (say 2–6 kHz, 10 ms) through a speaker and record with the laptop microphone. Correlate the recording with the chirp (Section 17's code, with `fs = 48000`) and you'll see peaks for the direct sound and each wall echo. Keep the volume low and the chirp short; it's annoying and your ears matter.
2. **Near-ultrasonic:** many speakers and microphones work up to around 18–20 kHz, quieter to humans (but not to pets).
3. **True 40 kHz:** drive a bare transducer from a Pico pin (via a transistor or a driver chip, with a chirp across the transducer's limited bandwidth, maybe 38–42 kHz), and digitize a second transducer through an op-amp at 200+ kHz. A Pico ADC with DMA, or a cheap USB audio interface that samples at 192 kHz, can do it.

#### What you gain

- **Range resolution** set by bandwidth, $\Delta R = v/2B$. A 40 kHz transducer's narrow bandwidth (a few kHz) limits you to several centimetres; a broadband audible chirp can do better.
- **Multiple echoes per ping:** the glass *and* the wall behind it, the chair leg *and* the wall.
- **Echo strength:** the height of each peak tells you something about the target.

The cost is processing, easy on a laptop (`scipy.signal.correlate(..., method="fft")`), slow but possible on a Pico.

> **Try It Yourself (10 mins):** In Section 17's code, add a second echo at 18.0 ms with half the amplitude. Can the matched filter separate them? Shrink the gap until the peaks merge and compare it to $v/2B$. Then narrow the chirp to 38–42 kHz and repeat.

### 31. Beamforming and Phased Arrays

One transducer has one fixed beam. Several transducers in a row, fed with carefully timed signals, form a beam you can **steer electronically** with no moving parts. That's a **phased array**: medical ultrasound, naval sonar, 5G antennas and modern radar all work this way.

#### Delay and sum

Imagine $N$ elements spaced $d$ apart. A wave arriving from angle $\theta$ (measured from straight ahead, "broadside") reaches each element a little later than the previous one:

$$
\Delta t = \frac{d \sin\theta}{v}
$$

To *listen* in direction $\theta$, delay each element's signal to undo those differences and add them up. Waves from $\theta$ add in step; waves from elsewhere partly cancel. To *transmit* toward $\theta$, fire each element $\Delta t$ later than its neighbour.

#### Grating lobes: the spacing rule

If the elements are more than half a wavelength apart, there are other directions where the delays also line up by a whole wavelength. The array then hears (or sends) equally well in those **grating lobes**. The rule for a steerable array is $d \le \lambda/2$.

```python
import numpy as np
c, f = 343.0, 40_000
lam = c / f
d = 0.016                        # 16 mm between transducer centres
for steer in (0, 10, 20):
    dt = d * np.sin(np.radians(steer)) / c
    print(f"steer {steer:2d} deg: delay per element {dt * 1e6:5.1f} us")
print(f"lambda {lam * 1e3:.1f} mm, spacing {d / lam:.2f} lambda")
# Grating lobes appear where sin(theta) = sin(steer) + m * lam / d
s = np.sin(np.radians(20)) - lam / d
print(f"grating lobe at {np.degrees(np.arcsin(s)):.0f} deg")
```
```text
steer  0 deg: delay per element   0.0 us
steer 10 deg: delay per element   8.1 us
steer 20 deg: delay per element  16.0 us
lambda 8.6 mm, spacing 1.87 lambda
grating lobe at -11 deg
```

That's the hobbyist's problem in one line: 16 mm transducers can't be placed closer than 16 mm, which is almost $2\lambda$ at 40 kHz. Steer to 20° and a full-strength copy of your beam appears at −11°.

![Array response in decibels versus angle for a four-element array steered to 20 degrees. With half-wavelength spacing there is one main lobe at 20 degrees; with 1.9-wavelength spacing extra full-height grating lobes appear at other angles.](figures/fig_array_factor.svg)

*Figure 16. Four elements steered to 20°: half-wavelength spacing (blue) gives one beam; 16 mm spacing at 40 kHz (red) gives grating lobes.*

#### A small demo you can build

A practical first array is **receive-only**: one HC-SR04-style transmitter can (driven from a pin) and two or three receiver cans in a row, each through an op-amp into one of the Pico's three exposed ADC pins (GP26–GP28; for four or more channels, use an external ADC or a board with more ADC inputs). Start with **two receivers**: the arrival-time difference $\Delta t$ between them gives the bearing of a reflector, $\theta = \arcsin(v\,\Delta t / d)$, with no ambiguity as long as $v\,\Delta t < d$. With three (or four via an external ADC), sample all channels, then compute delay-and-sum for every angle from −60° to +60° and plot echo strength against angle and range: a tiny sonar image. Remember the Pico samples its ADC channels in turn, so each channel is offset by one sample period; correct for it in your delays. Smaller 10 mm transducers get you closer to the spacing rule.

> **Try It Yourself (8 mins):** Two receivers are 20 mm apart. An echo hits the left one 25 µs before the right. What's the bearing? Then edit the code: what spacing would you need at 40 kHz to avoid grating lobes entirely?

### 32. IR Proximity, Doppler Radar Modules, Structured Light and Depth Cameras

The same emit-and-listen chain powers a crowd of other sensors. Here are the ones you'll actually meet.

#### Infrared proximity and triangulation

- **Reflective IR sensors** (an IR LED beside a phototransistor, like the TCRT5000) say "something is close" at a few millimetres to centimetres: line followers and paper sensors.
- **Triangulation rangers** (the Sharp GP2Y0A21-style modules) don't time anything. An IR spot lands on the target, and a lens images it onto a position-sensitive detector; the spot's position shifts with distance. Their analog output is nonlinear (roughly proportional to $1/d$) and they have a minimum range, but they're fast and immune to soft-material problems.
- **38 kHz receiver modules** (the TV-remote kind) with a modulated IR LED make a robust, eye-safe break-beam (Section 22).

#### Doppler radar modules, used as sold

Small motion-sensor modules at 10.525 GHz (the HB100 family) and 24 GHz (the CDM324 family) transmit a few milliwatts and mix the echo with their own signal, outputting the **Doppler tone** directly. The rule from Section 5 gives about **70 Hz per m/s** at 10.525 GHz and **161 Hz per m/s** at 24.125 GHz. The tone is only microvolts to millivolts, so add an op-amp gain stage (Section 10) of a few hundred to a few thousand, sample it at a few kHz, and use the FFT (Section 16) to read speed. Cheaper "microwave motion switch" boards just give a digital output when something moves.

In the US, 10.525 GHz and 24.125 GHz fall inside FCC Part 15 field-disturbance bands (47 CFR § 15.245), but bare hobby boards like the HB100 and CDM324 usually lack their own FCC modular certification (FCC ID). Personal home-built bench prototypes (up to five units, not sold) fall under the US home-built rule (47 CFR § 15.23) provided you use good engineering practice and cause no harmful interference; outside the US—including parts of Europe under ETSI/RED—10.525 GHz is not universally license-free, so check your local band rules before powering a module on. Never modify antennas, add amplifiers or change frequencies. And motion sensing goes through walls and doors at these frequencies: point them at your own space, not your neighbour's.

#### Structured light and depth cameras

- **Structured light** projects a known pattern (dots or stripes) in infrared and watches how it deforms on surfaces; a camera offset from the projector turns the deformation into depth by triangulation. The original Kinect (2010) and phone face-unlock dot projectors work this way.
- **Active stereo** uses two cameras plus a projected texture so even blank walls have features to match (Intel RealSense D400 series).
- **ToF cameras** measure phase shift at every pixel (Section 27's AMCW method), as in the second-generation Kinect and many phone depth sensors.

A depth camera on a Raspberry Pi with Python is a fantastic next project after Part 6, but it captures people as easily as furniture. Use it on objects and spaces you own, and on people only with their clear agreement.

> **Try It Yourself (5 mins):** A 10.525 GHz module outputs a 350 Hz tone. How fast is the target, in m/s and km/h? Then revisit your three devices from Section 1's exercise: for each, which section of this guide describes how it works?

---

## Part 6: Build a Scanning Rangefinder

### 33. The Plan, the Parts and the Wiring

Time to put everything together. Over the next six sections you'll build a **scanning rangefinder**: a VL53L1X laser ToF sensor and an HC-SR04 sonar side by side on a servo, sweeping 180° across a room, streaming readings to Python on your laptop, which draws a 2D map. Then you'll calibrate it, watch the two sensors disagree on glass, foam and angled surfaces, and fuse them into something better than either.

Each section starts with a **problem**, shows the code and real output, and says which earlier sections it leans on. All the laptop code is in `code/host/` and runs against `sim_scanner.py`, a simulator that prints exactly what the firmware prints (a made-up 4 m × 3 m room with a glass panel, a sofa, a box and a board leaning at 45°). Swap `--sim` for `--port` when your hardware is ready.

```mermaid
flowchart LR
    T["VL53L1X (I2C)"] --> P["Pico: firmware main.py"]
    S["HC-SR04 (trig/echo)"] --> P
    D["DS18B20 (1-Wire)"] --> P
    P -->|"PWM"| V["Servo pan mount"]
    P -->|"USB serial: angle,tof_mm,echo_us,temp_c"| H["Laptop: scan_view.py"]
    SIM["sim_scanner.py"] -.->|"same text lines"| H
    H --> C["calibrate.py"] --> F["fuse.py: fused map"]
```
*Figure 17. The scanner system. The simulator stands in for everything left of the USB cable.*

#### Wiring (Pico / Pico 2)

| Module pin | Pico pin | Notes |
| :--- | :--- | :--- |
| Servo signal (orange/yellow) | GP15 | 50 Hz PWM |
| Servo + (red) / − (brown) | Separate 5 V supply / GND | Share GND with the Pico; 470 µF across the supply |
| HC-SR04 VCC / GND | VBUS (5 V) / GND | |
| HC-SR04 TRIG | GP14 | 3.3 V is enough to trigger it |
| HC-SR04 ECHO | GP13 via 1 kΩ, with 2 kΩ to GND | Divider: 5 V → 3.3 V (Section 8) |
| VL53L1X VIN / GND | 3V3 / GND | |
| VL53L1X SDA / SCL | GP4 / GP5 | I2C0 |
| DS18B20 data | GP16, with 4.7 kΩ to 3V3 | Mount it in free air, not on the board |

For an Arduino Uno, use pins 9 (servo), 7 (TRIG), 6 (ECHO, no divider needed at 5 V), 4 (DS18B20, with its 4.7 kΩ pull-up to 5 V) and the board's SDA/SCL pins. Check that your VL53L1X breakout has **both** a 5 V-capable regulator on VIN **and** onboard I²C level shifters on SDA/SCL (Pololu and Adafruit boards do; 3.3 V-only breakouts like SparkFun Qwiic or bare 2.8 V modules need a 3.3 V supply and an I²C level shifter, because the VL53L1X chip's own pins are rated for only about 3.6 V, and leave XSHUT unconnected unless level-shifted).

**Mechanics:** mount both sensors on a small plate on the servo horn, facing the same way, as close together as you can, at the servo's axis. Keep the laser sensor's cover window clean and flush. Put the whole thing at about table height, pointing across the room, and remember the laser is Class 1 and the sonar is silent to you but not to your dog.

> **Try It Yourself (5 mins):** Before wiring, predict which sensor will "see" each of these in your room: a window, a sofa, a chair leg, a wall at a steep angle. Write your predictions down; Section 37 checks them.

### 34. Firmware: Sweep and Stream

**The problem:** move the servo one step, take one reading from each sensor, send a line of text, repeat, without any sensor interfering with another.

The firmware (`code/pico/main.py`) is deliberately simple: it prints **raw** readings (millimetres from the laser, microseconds from the sonar, °C from the thermometer) and does no math. Keeping the conversion on the laptop means you can recalibrate without reflashing. It sweeps 0→180°, then 180→0°, marking each sweep with a `#sweep N` line.

```python
# main.py: scanning rangefinder firmware for a Pico / Pico 2 (MicroPython)
# Needs vl53l1x.py (MIT, github.com/drakxtwo/vl53l1x_pico) on the board.
# Prints: angle_deg,tof_mm,echo_us,temp_c   (-1 = no reading)
from machine import Pin, PWM, I2C, time_pulse_us
import time
import onewire, ds18x20
from vl53l1x import VL53L1X

STEP = 2                 # degrees per step
SETTLE_MS = 80           # let the servo stop wobbling (and old echoes die)

servo = PWM(Pin(15))
servo.freq(50)           # hobby servos expect a pulse every 20 ms

def set_angle(deg):
    us = 500 + deg * 2000 // 180          # 0 deg = 0.5 ms ... 180 deg = 2.5 ms
    servo.duty_ns(us * 1000)

trig = Pin(14, Pin.OUT, value=0)
echo = Pin(13, Pin.IN)   # through a 1k/2k divider: the HC-SR04 echo is 5 V

def echo_us():
    trig.value(1)
    time.sleep_us(10)    # 10 us trigger pulse starts the 40 kHz burst
    trig.value(0)
    t = time_pulse_us(echo, 1, 30000)     # negative on timeout
    return t if t > 0 else -1

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400000)
tof = VL53L1X(i2c)

def tof_mm():
    d = tof.read()
    return d if 0 < d < 4000 else -1

ds = ds18x20.DS18X20(onewire.OneWire(Pin(16)))
roms = ds.scan()

def temp_c():
    if not roms:
        return 20.0                        # no sensor: assume 20 C
    ds.convert_temp()
    time.sleep_ms(750)                     # 12-bit conversion time
    return ds.read_temp(roms[0])

sweep = 0
while True:
    sweep += 1
    t = temp_c()                           # once per sweep is plenty
    print("#sweep", sweep)
    angles = range(0, 181, STEP) if sweep % 2 else range(180, -1, -STEP)
    for a in angles:
        set_angle(a)
        time.sleep_ms(SETTLE_MS)
        print("{},{},{},{:.1f}".format(a, tof_mm(), echo_us(), t))
```

Copy both files with `mpremote cp vl53l1x.py : && mpremote cp main.py :` and reset the board; it starts sweeping. An equivalent Arduino sketch (`code/arduino/scanner/scanner.ino`) uses Pololu's VL53L1X library and also rejects readings whose range status isn't valid.

Design notes: the 80 ms settle time does double duty, letting the servo stop and the previous ping's echoes fade (Section 28's 60 ms rule). Servo pulse widths vary by brand; if yours buzzes at the ends, narrow the 500–2500 µs range. The `-1` convention makes "no reading" explicit instead of letting a timeout masquerade as distance zero.

> **Try It Yourself (5 mins):** A full sweep at 2° steps is 91 readings. Estimate how long one sweep takes, including the temperature conversion. How would you halve it without losing resolution in the middle of the room?

### 35. Host Side: Receive and Plot a 2D Map

**The problem:** turn text lines into a picture of the room.

`scan_view.py` reads lines (from the simulator or the serial port), parses each sweep, converts the sonar's microseconds to millimetres with the textbook 343 m/s, converts polar (angle, distance) to Cartesian, and plots both sensors (Sections 4 and 27).

```bash
cd code/host
uv run --with numpy --with matplotlib python scan_view.py --sim --out scan.svg
# with hardware:
uv run --with numpy --with matplotlib --with pyserial python scan_view.py --port /dev/ttyACM0
```
```text
saved scan.svg: 91 readings
```

![A 2D map of the simulated room. Red laser points trace the walls, box, sofa and the far wall behind the glass panel. Blue sonar points form arcs: they hug the walls too close in places, draw a curve where the glass panel is, and miss the sofa and the angled board.](figures/fig_scan_raw.svg)

*Figure 18. One simulated sweep. Gray lines are the true room. Red: laser. Blue: sonar.*

Read Figure 18 slowly; it's the whole of Part 1 in one picture. The **laser** traces walls, the box and the sofa crisply, but looks straight **through the glass panel** to the far wall. The **sonar** draws the glass panel as a bright arc (it reflects sound perfectly), misses most of the **sofa** (foam soaks up sound) and the **45° board** (the echo sails off sideways), and pulls the side walls **inward**: its wide cone reports the nearest thing *anywhere* in the beam, plotted along the beam's centre. The points are also about 2% too close overall, because the simulated room is at 30 °C.

> **Try It Yourself (5 mins):** Run `scan_view.py --sim`. Then edit `sim_scanner.py` to set `ROOM_TEMP_C = 5.0` and run it again: which way do the sonar points move, and by how much at the far wall?

### 36. Calibrating Both Sensors

**The problem:** both sensors have **bias**: the laser adds a fixed offset, the sonar module has a small built-in delay, and the speed of sound depends on temperature. Averaging can't fix bias (Section 15). Calibration can.

The procedure: point the scanner straight ahead (90°) at a flat, matte board. Put the board at several distances measured carefully with a tape from the sensor's face (300 mm to 2.4 m), take 20 readings at each, and save rows of `true_mm,tof_mm,echo_us,temp_c`. Then fit straight lines (as with the spectrometer in Section 24):

$$
\text{tof} = g\,d + b \quad\Rightarrow\quad d = \frac{\text{tof} - b}{g},
\qquad
t_{\text{echo}} = \frac{2}{v}\,d + t_0
$$

The sonar fit is a bonus: its slope *measures the speed of sound*, and its intercept is the module's latency $t_0$.

```bash
uv run --with numpy python calibrate.py --sim      # or: --csv my_board.csv
```
```text
laser : gain 0.9968, offset +14.2 mm
sonar : latency +34.9 us, speed 349.2 m/s (temperature 30.0 C predicts 349.5 m/s)
 true   laser_fix  sonar_fix  laser_sd
  300      298.8      300.0       5.2
  600      598.7      599.6       6.3
  900      902.7      900.7       5.1
 1200     1202.7     1199.5       9.6
 1800     1796.1     1800.4       8.6
 2400     2401.1     2399.8      12.7
wrote calib.json
```

The simulator has a 15 mm laser offset, 0.5% gain error and 40 µs sonar latency baked in, and the fit recovers them to within the noise. The measured speed of sound agrees with the temperature formula to 0.1%. After correction, both sensors land within a few millimetres of the truth.

#### The error budget

Calibration tells you what's left. An **error budget** lists every source, sizes each, and combines independent ones by root-sum-square:

```python
import math
d = 3000.0                                   # mm, target distance
terms = {                                     # one-sigma contributions, mm
    "laser noise (single reading)": 3 + 0.004 * d,
    "calibration residual": 4.0,
    "mount wobble / tilt": 3.0,
}
radial = math.sqrt(sum(v**2 for v in terms.values()))
lateral = d * math.tan(math.radians(1.0))    # 1 degree servo angle error
for k, v in terms.items():
    print(f"{k:30s} {v:5.1f} mm")
print(f"{'radial total (RSS)':30s} {radial:5.1f} mm")
print(f"{'sideways, from 1 deg of angle':30s} {lateral:5.1f} mm")
```
```text
laser noise (single reading)    15.0 mm
calibration residual             4.0 mm
mount wobble / tilt              3.0 mm
radial total (RSS)              15.8 mm
sideways, from 1 deg of angle   52.4 mm
```

The surprise is the last line: a cheap servo's one degree of slop moves a point 5 cm sideways at 3 m, three times the range error. **The biggest error is often not the sensor.** That's where to spend your next dollar (a better servo or a stepper motor), not on a fancier rangefinder.

> **Try It Yourself (10 mins):** With real hardware, run the calibration at five distances and save a CSV. With the simulator, change `TOF_OFFSET_MM` to 40 and confirm `calibrate.py` finds it. Then add a "temperature sensor error, 0.5 °C" line to the sonar's budget at 3 m.

### 37. Laser vs. Sonar: Glass, Foam and Angles

**The problem:** your two calibrated sensors still disagree, sometimes by a metre. Which one is wrong? Usually neither. They're answering different questions.

| What you see in the map | Sonar says | Laser says | What's really there |
| :--- | :--- | :--- | :--- |
| Sonar arc in front of a laser wall | Something at 1.8 m | Wall at 3 m | Glass: sound reflects (Section 6), light passes |
| Laser points, sonar missing | Nothing | Sofa at 2.2 m | Foam: sound absorbed |
| Laser points, sonar too far | A wall somewhere else | Board at 1.6 m | Steep angle: specular echo deflected (Figure 3) |
| Sonar points inside the side walls | Nearer than the wall | Wall | Wide cone: nearest thing anywhere in the beam |
| Both agree | Same distance | Same distance | Matte surface, head-on |

Check these against your predictions from Section 33. Then test on real objects: a window, a sofa cushion, a hardcover book tilted at 0°, 20° and 45°, a chair leg and a mirror. Record which sensor gets each one right.

The key insight for fusion: **sonar disagreement carries information.** When the sonar says "nearer" than a valid laser reading, there's something in the cone the laser didn't see: glass, or an object off to the side. A robot should *not drive there*, even though the laser map says it's clear. When the sonar says "farther" or nothing at all, the laser is almost always right.

> [!TIP]
> **Glass is the classic robot-killer.** Robot vacuums and delivery robots carry sonar or bumpers precisely because laser and camera sensors can see right through glass doors. Two different physics beats one perfect sensor.

> **Try It Yourself (10 mins):** In `sim_scanner.py`, change the glass panel's material to `"wall"` and rerun `scan_view.py`. Then move the 45° board to face the scanner squarely. Predict each change before you run it.

### 38. Sensor Fusion and Temperature Compensation

**The problem:** combine two noisy, differently-flawed sensors into one answer that's better than either.

#### Step 1: temperature compensation

Replace the fixed 343 m/s with the live temperature in every sonar conversion (Section 28), and subtract the calibrated latency. This alone removes the 2% scale error in Figure 18.

#### Step 2: weighting by trust

When two readings of the same thing agree, average them, but weight each by how much you trust it. The optimal weights for independent errors are **inverse variances**:

$$
\hat d = \frac{d_L/\sigma_L^2 + d_S/\sigma_S^2}{1/\sigma_L^2 + 1/\sigma_S^2},
\qquad
\sigma^2 = \frac{1}{1/\sigma_L^2 + 1/\sigma_S^2}
$$

The combined uncertainty is always smaller than either alone. When they *disagree* by more than about three combined sigmas, averaging is wrong: you apply the rules from Section 37 instead. Here's the core of `fuse.py`:

```python
import math

def fuse(laser, sonar):
    """Return (map_mm, label, arc_mm); None where a sensor had nothing."""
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

print(fuse(1500, 1510), fuse(3000, 1800), fuse(2200, None))
```
```text
(1501.1392244834813, 'agree', None) (3000, 'sonar nearer', 1800) (2200, 'laser only', None)
```

Points come from the laser's narrow beam; a "sonar nearer" result is drawn as an **arc** across the sonar's cone, meaning "something is somewhere in here." Run it:

```bash
uv run --with numpy --with matplotlib python fuse.py --sim --out fused.svg
```
```text
 30  agree
  5  laser only
 14  sonar farther (echo deflected)
 42  sonar nearer
saved fused.svg
```

![The fused map: walls, box and sofa traced by points colored by whether the sensors agreed; faint blue arcs mark where the sonar heard something nearer than the laser, densest across the glass panel.](figures/fig_scan_fused.svg)

*Figure 19. Fused map. Green: both agree. Purple: sonar heard something nearer (blue arcs). The glass panel, invisible to the laser, shows up as a dense band of arcs.*

#### Step 3: fusing over time (the Kalman idea)

Repeated sweeps give repeated readings of the same spot. A **Kalman filter** keeps a running estimate and its uncertainty, and blends in each new reading with a gain $K = P/(P + R)$: the ratio of how unsure the estimate is ($P$) to how unsure the reading is ($R$). Unsure estimate, trustworthy reading: big gain, jump toward the reading. Confident estimate, noisy reading: small gain, barely move.

```mermaid
flowchart TD
    A["Estimate x, uncertainty P"] --> B["Predict: x stays, P grows by Q"]
    B --> C["Measure: reading z with noise R"]
    C --> D["Gain K = P / (P + R)"]
    D --> E["Update: x += K (z - x), P = (1 - K) P"]
    E --> A
```
*Figure 20. The one-dimensional Kalman loop.*

```python
import random

random.seed(3)
true = 1500.0                       # mm, a wall that isn't moving
x, P = 1000.0, 500.0**2             # first guess, and how unsure we are (variance)
Q = 1.0                             # process noise: how much the truth may drift

def update(x, P, z, R):
    K = P / (P + R)                 # Kalman gain: trust in the new reading
    return x + K * (z - x), (1 - K) * P

for step in range(6):
    P += Q                                              # predict: still here, less sure
    sonar = true + random.gauss(0, 25)                  # sonar: sigma 25 mm
    x, P = update(x, P, sonar, 25.0**2)
    laser = true + random.gauss(0, 8)                   # laser: sigma 8 mm
    x, P = update(x, P, laser, 8.0**2)
    print(f"step {step}: estimate {x:7.1f} mm, sigma {P**0.5:4.1f} mm")
```
```text
step 0: estimate  1509.2 mm, sigma  7.6 mm
step 1: estimate  1507.1 mm, sigma  5.4 mm
step 2: estimate  1503.8 mm, sigma  4.5 mm
step 3: estimate  1504.3 mm, sigma  3.9 mm
step 4: estimate  1504.5 mm, sigma  3.6 mm
step 5: estimate  1504.1 mm, sigma  3.3 mm
```

The **complementary filter**, popular for tilt sensors, is the same intuition with a fixed gain: trust a fast-but-drifting sensor (a gyroscope) for quick changes and a slow-but-honest one (an accelerometer) for the long-term average, as `angle = 0.98 * (angle + gyro * dt) + 0.02 * accel_angle`. Real Kalman filters extend this to many variables at once; the Pro Enough guides to Calculus and Differential Equations cover the math underneath.

> **Try It Yourself (10 mins):** In the Kalman code, set the sonar's assumed `R` to `8.0**2` (lying about its quality) and compare the final estimates over several seeds. Then make `true` jump to 1600 at step 3: how many steps does the filter take to follow, and how does raising `Q` change that?

### 39. Enclosures, Power and Making It Reliable

**The problem:** it works on the bench on Tuesday and fails in the living room on Wednesday.

- **Power the servo separately.** A servo's start-up current spike is the number-one cause of random Pico resets. Use a separate 5 V supply (a USB power bank with a cut cable, or a 5 V regulator module), a 470 µF capacitor at the servo, and a shared ground (Section 9).
- **Short wires, solid joints.** Move from breadboard to a soldered protoboard once it works. Keep I²C wires under about 30 cm, and twist the sonar's TRIG/ECHO pair with a ground wire if runs are long.
- **Enclosure rules for sensors:** the sonar's cans must poke **through** the enclosure, not sit behind a wall (plastic blocks ultrasound). The ToF sensor needs either an open hole or a cover window made for it (IR-transparent at 940 nm, very close to the sensor, with a light barrier between emitter and receiver); a random acrylic sheet causes crosstalk (Section 23). Mount the temperature sensor outside the box, away from the Pico and regulator, which run warm.
- **Make failures visible.** The firmware prints `-1` instead of zero for no reading, and the host skips garbled lines rather than crashing. Add a watchdog (`machine.WDT(timeout=5000)` on the Pico, fed once per reading) so a hung I²C bus restarts the board instead of freezing it.
- **Log everything.** Save raw serial lines to a file with a timestamp before processing them; then a strange reading from last night can be replayed through `fuse.py --log` today.
- **Test the edges:** a full sweep in direct sunlight (the ToF sensor's range drops), a cold room, a warm room, a hand on the sensor (minimum range), and an empty hallway (maximum range).

> [!NOTE]
> **Reliability is a design choice, not luck.** Every item above is cheaper to do now than to debug later. Engineers keep a short "it broke because" log; three entries in, patterns appear.

> **Try It Yourself (5 mins):** Write down three ways your scanner could fail silently (giving plausible but wrong numbers rather than an error). For each, name one check in firmware or host code that would catch it.

### 40. My Device Doesn't Work, Now What?

Sensor projects fail in a small number of ways. Work from the physical layer up, and change one thing at a time.

```mermaid
flowchart TD
    A["Device misbehaves"] --> B{"Power OK at the module pins?"}
    B -->|"No"| B1["Fix supply, grounds, capacitors (Sec. 9)"]
    B -->|"Yes"| C{"Board talks? (REPL, i2c.scan, serial)"}
    C -->|"No"| C1["Wiring, pins, logic levels (Sec. 8, 12)"]
    C -->|"Yes"| D{"Raw readings change when the target moves?"}
    D -->|"No"| D1["Scope the signal; check sensor and target"]
    D -->|"Yes"| E{"Numbers right vs. a tape?"}
    E -->|"No"| E1["Units, factor of 2, calibration (Sec. 36)"]
    E -->|"Yes"| F["Noise or glitches: filter, physics (Sec. 15, 37)"]
```
*Figure 21. Debug from the bottom up.*

| Symptom | Likely cause | Check or fix |
| :--- | :--- | :--- |
| Board resets when the servo moves | Brownout | Separate servo supply, capacitor, shared GND |
| `i2c.scan()` returns `[]` | Wiring, swapped SDA/SCL, no power | Multimeter on VIN; swap SDA/SCL; check pins |
| Sonar always times out | ECHO not reaching the pin, or blind/too far | Scope ECHO; check divider; target 0.3–2 m head-on |
| Sonar reads exactly 2× or ½ the distance | Forgot or doubled the round-trip /2 | $d = vt/2$, once |
| Sonar random short readings | Measuring the previous ping's echo | Wait ≥ 60 ms between pings |
| Distances a few % off, varying by day | Temperature | Live speed of sound (Section 38) |
| Laser reads constant short value | Crosstalk from a cover window, or a finger smudge | Remove window; clean the sensor |
| Laser reads far wall through a window | It's glass | That's physics; fuse with sonar |
| Laser noisy outdoors | Sunlight swamping the SPADs | Short mode, longer timing budget, shade it |
| Map smeared or skewed | Servo angle error, sensor not on the axis | Calibrate the angle; check the error budget |
| Garbled serial lines | Baud mismatch or several writers | Match rates; one `print` per line |

Then the general habits: **reproduce it** (log until you can make it fail on purpose); **check units and the factor of 2** (name variables `echo_us`, `dist_mm`); **check limiting cases** (a hand on the sensor reads its minimum, an empty hallway its maximum); **sanity-estimate** ("1 m of sonar is about 5.8 ms"); **swap one part** (a spare HC-SR04 settles "is it the module?" in a minute); **simulate** (if the host code fails on the simulator too, it isn't the hardware); and **ask well**: post the wiring table, code, expected and actual results, and a scope screenshot.

> **Try It Yourself (10 mins):** Break the simulator on purpose: in `scan_view.py`, change `/ 2.0` to `/ 1.0` in `echo_to_mm`, and in `sim_scanner.py` set `ECHO_LATENCY_US = 400`. Use the table and the flowchart to diagnose each from the map alone, then fix them.

---

## Appendix A: The "Pro Enough" Sensing Cheat Sheet

Grouped by job. The section number tells you where the full story lives.

### Waves, Time of Flight and Doppler
| You want | Formula | Notes |
| :--- | :--- | :--- |
| Wavelength | $\lambda = v/f$ | Section 3 |
| Distance from echo time | $d = v t / 2$ | Divide by 2, once (Section 4) |
| Sound in air | $v \approx 331.3 + 0.606\,T$ m/s | $T$ in °C (Section 28) |
| Doppler shift of an echo | $f_D \approx 2 v_r f_0 / c$ | Section 5 |
| Decibels (power / amplitude) | $10\log_{10}(P_2/P_1)$ / $20\log_{10}(A_2/A_1)$ | Section 5, 15 |
| Echo falloff | wall $1/r^2$; small target $1/r^4$ | 6 or 12 dB per doubling |
| Reflection (sound / light, head-on) | $\left(\frac{Z_2-Z_1}{Z_2+Z_1}\right)^2$ / $\left(\frac{n_2-n_1}{n_2+n_1}\right)^2$ | Glass: 4% per surface (Section 6) |

### Handy Numbers
| Quantity | Value |
| :--- | :--- |
| Speed of light $c$ | 299,792,458 m/s (exact); about 30 cm per ns |
| Sound in air, 20 °C | about 343 m/s = 0.343 mm/µs; 1 m round trip ≈ 5.8 ms |
| Sound in water | about 1,480 m/s fresh, 1,500 m/s sea |
| Planck constant $h$ | $6.626\,070\,15\times10^{-34}$ J·s (exact) |
| Elementary charge $e$ | $1.602\,176\,634\times10^{-19}$ C (exact) |
| Doppler per m/s | 10.525 GHz: about 70 Hz; 24.125 GHz: about 161 Hz; 40 kHz sonar: about 233 Hz |
| HC-SR04 | 40 kHz, 10 µs trigger, ≥ 60 ms between pings, about 2 cm–4 m |
| VL53L1X | 940 nm Class 1, I²C 0x29, up to about 4 m, about 27° field of view |

### Electronics
| You want | Formula or rule | Notes |
| :--- | :--- | :--- |
| Ohm's law / power | $V = IR$, $P = VI$ | Section 8 |
| LED resistor | $R = (V_s - V_f)/I$ | Round up |
| Voltage divider | $V_o = V_i R_2/(R_1+R_2)$ | 1 kΩ / 2 kΩ: 5 V → 3.33 V |
| NPN switch base resistor | $R_B \approx (V_{pin} - 0.7)/(I_{load}/10)$ | Section 10 |
| Non-inverting gain | $G = 1 + R_f/R_g$ | Bandwidth ≈ GBW / G |
| Photocurrent / TIA | $I_p = \mathcal{R} P$, $V = I_p R_f$ | Section 11 |
| TIA bandwidth | $f \approx 1/(2\pi R_f C_f)$ | Gain vs. speed |

### Signal Processing
| You want | Formula or tool | Notes |
| :--- | :--- | :--- |
| ADC step | $V_{ref}/2^N$ | Pico: 0.81 mV; `read_u16()` is 0–65535 |
| Avoid aliasing | $f_s > 2 f_{max}$ | Filter before the ADC |
| Noise after averaging | $\sigma/\sqrt{N}$ | Doesn't fix bias |
| Kill spikes | median of 3–9 | Then average or EMA |
| EMA | $y_n = \alpha x_n + (1-\alpha) y_{n-1}$ | Small $\alpha$ = smooth |
| FFT bin width | $f_s/N$ | `np.fft.rfft(x * np.hanning(n))` |
| Matched filter | `scipy.signal.correlate(rx, pulse)` | Peak = echo time |
| Chirp range resolution | $\Delta R = v/2B$ | Gain ≈ $T B$ |

### Lasers, Optics and LiDAR
| You want | Formula | Notes |
| :--- | :--- | :--- |
| Photon energy | $E = hc/\lambda$ | eV: divide by $e$ |
| Rayleigh range / divergence | $z_R = \pi w_0^2/\lambda$, $\theta = \lambda/(\pi w_0)$ | Section 20 |
| Beam radius | $w(z) = w_0\sqrt{1+(z/z_R)^2}$ | |
| Grating | $d\sin\theta = m\lambda$ | Section 24 |
| Michelson | $\Delta d = N\lambda/2$ | Section 25 |
| Phase-shift range / ambiguity | $R = c\varphi/(4\pi f_m)$, $c/(2f_m)$ | Section 27 |
| FMCW range | $R = cTf_b/(2B)$ | Section 27 |
| Laser classes we build | 1, 1M, 2, 2M; 3R with precautions | Never 3B or 4 (Section 21) |

### Arrays and Fusion
| You want | Formula | Notes |
| :--- | :--- | :--- |
| Steering delay per element | $\Delta t = d\sin\theta / v$ | Section 31 |
| No grating lobes | $d \le \lambda/2$ | 4.3 mm at 40 kHz |
| Two-receiver bearing | $\theta = \arcsin(v\Delta t/d)$ | |
| Inverse-variance fusion | $\hat d = \frac{\sum d_i/\sigma_i^2}{\sum 1/\sigma_i^2}$ | Section 38 |
| Kalman gain (1D) | $K = P/(P+R)$ | Section 38 |
| Error budget | $\sqrt{\sum \sigma_i^2}$ | Lateral error $= d\tan(\delta\theta)$ |

### MicroPython Snippets (Pico)
| Job | Code |
| :--- | :--- |
| Time a pulse | `time_pulse_us(Pin(13, Pin.IN), 1, 30000)` |
| Elapsed µs safely | `time.ticks_diff(time.ticks_us(), t0)` |
| Servo angle | `s = PWM(Pin(15)); s.freq(50); s.duty_ns((500 + deg*2000//180)*1000)` |
| I²C scan | `I2C(0, sda=Pin(4), scl=Pin(5)).scan()` |
| ADC volts | `ADC(26).read_u16() * 3.3 / 65535` |
| Pin interrupt | `pin.irq(handler, Pin.IRQ_RISING \| Pin.IRQ_FALLING)` |
| Watchdog | `wdt = machine.WDT(timeout=5000)`; `wdt.feed()` |

### Greek Letters Used in This Guide
| Symbol | Name | Meaning here |
| :--- | :--- | :--- |
| $\lambda$ | lambda | wavelength |
| $\theta$ | theta | angle (beam, steering, diffraction) |
| $\varphi$ | phi | phase; azimuth in point clouds |
| $\sigma$ | sigma | standard deviation (noise) |
| $\alpha$ | alpha | EMA smoothing factor |
| $\rho$ | rho | density |
| $\tau$ | tau | echo delay |
| $\Delta$ | delta | "change in" or resolution |
| $\pi$ | pi | 3.14159… |
| $\mu$ | mu | micro- ($10^{-6}$) |
| $\Omega$ | omega | ohm (resistance unit) |

---

## Appendix B: The "Pro Enough" Glossary

### A
- **A-scan:** A plot of echo strength against time (or range) for a single ping.
- **ADC (Analog-to-Digital Converter):** Circuit that measures a voltage and outputs a number.
- **Active stereo:** Depth sensing with two cameras plus a projected pattern so blank surfaces have texture.
- **Aliasing:** A frequency above Nyquist appearing as a false lower frequency after sampling.
- **AMCW (Amplitude-Modulated Continuous Wave):** Ranging by the phase shift of a brightness modulation; also "phase-shift" ranging.
- **Ambiguity range:** The distance after which a phase-shift rangefinder's readings repeat.
- **Acoustic impedance (Z):** Density times speed of sound; mismatches cause reflection.
- **Arduino:** Family of microcontroller boards and the C++ environment that programs them.
- **Attenuation:** Loss of wave strength with distance from spreading, absorption and scattering.

### B
- **Bandwidth (B):** Range of frequencies a signal occupies or a circuit passes.
- **Baud rate:** Symbols (bits, for a UART) sent per second.
- **Beamforming:** Combining several elements with delays to steer or shape a beam.
- **Beamsplitter:** Optic that divides a beam into two (and recombines two into one).
- **Beat frequency:** Difference frequency produced when two close frequencies mix; FMCW's range signal.
- **Bias:** Consistent error in one direction; removed by calibration, not averaging.
- **Blind zone:** Minimum range of a sonar, set by transducer ringing.
- **Blink (aversion) response:** Reflex that limits accidental exposure to bright visible light to about 0.25 s; the basis of Class 2.
- **BOOTSEL / UF2:** The Pico's bootloader button, and the firmware file format you drag onto it.
- **BPW34:** Common small silicon PIN photodiode.
- **Brownout:** A supply voltage dip that resets or confuses a microcontroller.

### C
- **Calibration:** Comparing readings to known truths and fitting a correction.
- **CDM324:** Family of 24 GHz Doppler radar modules.
- **Chirp:** A pulse whose frequency sweeps over time.
- **CHIRP sonar:** Fish-finder technique using swept-frequency pulses and matched filtering.
- **Class (laser):** IEC 60825-1 hazard category: 1, 1M, 2, 2M, 3R, 3B, 4.
- **CloudCompare:** Free desktop program for viewing and editing point clouds.
- **CO₂ laser:** Gas laser at 10.6 µm used for cutting and engraving; Class 4.
- **Coherence / coherence length:** How long a wave keeps a fixed phase relationship, and the distance over which it does.
- **Collimation:** Making a beam's rays nearly parallel.
- **Comparator:** Circuit whose output switches high or low depending on which input is larger.
- **Complementary filter:** Fixed-weight blend of a fast-drifting and a slow-honest sensor.
- **Constructive / destructive interference:** Waves adding to a bigger wave / cancelling.
- **Correlation:** Sliding one signal along another, multiplying and summing, to find where they match.
- **Crosstalk:** Unwanted signal leaking between channels; in ToF sensors, light reflected from a cover window.
- **CW (Continuous Wave):** A laser or signal that runs steadily rather than pulsing.

### D
- **dB (decibel):** Logarithmic ratio: $10\log_{10}$ of power ratio.
- **Debounce:** Requiring a condition to persist before acting on it.
- **Decoupling capacitor:** Small capacitor near a part's power pins that smooths current spikes.
- **Delay-and-sum:** Basic beamforming: delay each element's signal, then add.
- **Desmos / GeoGebra:** Free browser graphing tools.
- **Diffraction grating:** Surface with many fine lines that spreads light by wavelength.
- **Diffuse reflection:** Scattering in many directions from a rough surface.
- **Diode laser:** Semiconductor laser pumped by electric current.
- **Divergence:** The angle at which a beam spreads.
- **Doppler effect:** Frequency shift caused by relative motion.
- **DPSS (Diode-Pumped Solid-State) laser:** Diode pumps a crystal; common in green pointers.
- **DS18B20:** Digital 1-Wire temperature sensor.

### E
- **Echosounder:** Sonar that measures depth below a boat or vehicle.
- **Electrolytic capacitor:** Large-value polarized capacitor; the stripe marks negative.
- **Electromagnetic wave:** Oscillating electric and magnetic fields: radio, microwaves, infrared, light.
- **EMA (Exponential Moving Average):** Running smoother $y = \alpha x + (1-\alpha)y$.
- **ENOB (Effective Number of Bits):** An ADC's real resolution once noise is counted.
- **Error budget:** List of error sources and their combined size.
- **ESP32:** Wi-Fi and Bluetooth microcontroller family from Espressif.
- **eV (electronvolt):** Energy unit, $1.602\times10^{-19}$ J; handy for photons.

### F
- **FCC Part 15:** US rules for low-power, license-free radio devices.
- **FFT (Fast Fourier Transform):** Fast algorithm for a signal's frequency content.
- **Fiber laser:** Laser whose gain medium is doped optical fiber.
- **Fish arch:** Arc shape a fish draws on a sonar waterfall as it crosses the cone.
- **Flash LiDAR:** LiDAR that illuminates the whole scene at once and images it with ToF pixels.
- **FMCW (Frequency-Modulated Continuous Wave):** Ranging by the beat between a swept signal and its echo.
- **Forward voltage ($V_f$):** Voltage across a lit LED or laser diode.
- **Fourier transform:** Representation of a signal as a sum of frequencies.
- **Free-space optical (FSO):** Data sent by light through air.
- **Frequency (f):** Cycles per second, in hertz.
- **Fringe:** Bright or dark band in an interference pattern.

### G
- **Gain (amplifier):** Output divided by input.
- **Gain medium:** Material in a laser that amplifies light once inverted.
- **Gaussian beam:** Ideal laser beam with a bell-shaped profile.
- **Grating lobe:** Unwanted extra beam from an array whose elements are too far apart.
- **Ground (GND):** Common 0 V reference.

### H
- **HB100:** Family of 10.525 GHz Doppler radar modules.
- **HC-SR04:** Two-transducer 40 kHz ultrasonic ranging module.
- **HeNe (helium-neon) laser:** Gas laser, usually 632.8 nm, with a high-voltage supply.
- **Hertz (Hz):** One cycle per second.
- **Histogram (ToF):** Count of photon arrival times used to find the echo.
- **Hysteresis:** Different switch-on and switch-off thresholds to prevent chatter.

### I
- **I²C (Inter-Integrated Circuit):** Two-wire bus (SDA, SCL) for sensors.
- **IEC 60825-1:** International laser safety and classification standard.
- **Infrared (IR):** Light just beyond red, invisible to the eye (about 700 nm to 1 mm).
- **Infrasound:** Sound below about 20 Hz.
- **Interferometer:** Instrument that measures by interfering two beams.
- **Interrupt (IRQ):** Hardware call to a function when an event happens.
- **Inverse-variance weighting:** Averaging with weights $1/\sigma^2$.

### J–K
- **JSN-SR04T:** Weatherproof single-transducer ultrasonic module; not for submersion.
- **Jupyter:** Notebook environment for running Python step by step.
- **Kalman filter:** Estimator that blends predictions and measurements by their uncertainties.
- **Kinect:** Microsoft depth camera line; first structured light, later ToF.

### L
- **Laser:** Light Amplification by Stimulated Emission of Radiation.
- **Laser power meter:** Instrument that measures beam power.
- **LED (Light-Emitting Diode):** Diode that glows by spontaneous emission.
- **LiDAR (Light Detection and Ranging):** Laser ranging repeated across many directions.
- **LiPo (lithium polymer):** Rechargeable lithium battery; fire risk if abused.
- **Logic analyzer:** Tool that records many digital lines and decodes buses like I²C and UART.
- **Logic level:** Voltage a board treats as high (3.3 V or 5 V).
- **LSB (Least Significant Bit):** One ADC step.

### M
- **Matched filter:** Correlation with the transmitted pulse; best linear detector in noise.
- **M² (beam quality factor):** How much a real beam diverges compared to an ideal Gaussian.
- **MCP6002:** Low-voltage rail-to-rail dual op-amp.
- **Median filter:** Takes the middle of the last few values; rejects spikes.
- **MEMS (Micro-Electro-Mechanical Systems):** Tiny machines on chips, such as scanning mirrors.
- **Michelson interferometer:** Two-arm interferometer using a beamsplitter and two mirrors.
- **MicroPython:** Python for microcontrollers.
- **MOSFET (Metal-Oxide-Semiconductor Field-Effect Transistor):** Voltage-controlled transistor switch.
- **MPE (Maximum Permissible Exposure):** Most light the eye or skin can take without injury.
- **mpremote:** Command-line tool to copy files to and talk with MicroPython boards.
- **Multimeter:** Meter for voltage, current, resistance and continuity.

### N–O
- **NIST (National Institute of Standards and Technology):** US measurement-science agency.
- **NPN transistor:** Bipolar transistor switched by base current (e.g. 2N2222).
- **NumPy / SciPy / matplotlib:** Python libraries for arrays, scientific algorithms and plotting.
- **Nyquist frequency:** Half the sample rate; the highest frequency you can capture.
- **OD (Optical Density):** Log-scale attenuation rating of laser eyewear at specific wavelengths.
- **Ohm's law:** $V = IR$.
- **1-Wire:** Single-data-wire bus used by the DS18B20.
- **Op-amp (operational amplifier):** High-gain differential amplifier tamed by feedback.
- **Open3D:** Python library for point clouds and 3D data.
- **Optical phased array:** Steering light by controlling phase across many emitters.
- **Oscilloscope:** Instrument that plots voltage against time.
- **Output coupler:** Partly transparent laser mirror that lets the beam out.

### P
- **Phased array:** Array steered electronically by timing or phase.
- **Phase (φ):** Position within a wave's cycle.
- **Photodiode:** Diode that turns light into current.
- **Pico / Pico 2:** Raspberry Pi microcontroller boards (RP2040 / RP2350).
- **Piezoelectric:** Material that flexes with voltage and makes voltage when flexed.
- **PIO (Programmable I/O):** Tiny timing state machines in RP2040/RP2350.
- **Planck constant (h):** Links photon energy and frequency.
- **PLY / PCD / LAS:** Common point-cloud file formats.
- **Point cloud:** Set of 3D points from a scanner.
- **Population inversion:** More atoms in the upper laser level than the lower.
- **Processing gain:** SNR improvement from filtering or correlation.
- **Pulse compression:** Long coded pulse with short-pulse resolution after matched filtering.
- **Pump:** Energy source that creates a laser's inversion.
- **PWM (Pulse-Width Modulation):** Repeating pulses of controlled width; drives servos.
- **pyserial:** Python package for talking to serial ports.

### R
- **Radar:** Radio Detection and Ranging.
- **Rail-to-rail:** Op-amp whose output swings near its supply voltages.
- **Raspberry Pi:** Small Linux computer with GPIO pins.
- **Rayleigh range ($z_R$):** Distance over which a beam stays near its waist size.
- **RealSense:** Intel depth-camera line using active stereo.
- **Refractive index (n):** How much a material slows light.
- **Region of interest (ROI):** Subset of a sensor's pixels or SPADs used for a reading.
- **Resonance:** Strong response at a natural frequency.
- **Resonator:** The mirrors that feed light back through a laser's gain medium.
- **Responsivity ($\mathcal{R}$):** Photodiode amps per watt of light.
- **Retroreflector:** Reflector that sends light straight back toward its source.
- **RP2040 / RP2350:** The microcontroller chips on the Pico and Pico 2.
- **RSS (Root-Sum-Square):** $\sqrt{\sum \sigma_i^2}$, for combining independent errors.
- **Ruby laser:** The first laser (Maiman, 1960), a flash-pumped ruby crystal.

### S
- **Sampling theorem:** Sample above twice the highest frequency to capture a signal.
- **Servo:** Motor that moves to an angle set by a PWM pulse.
- **SG90 / MG90S:** Common micro servos (plastic / metal gears).
- **sigrok / PulseView:** Open-source logic-analyzer software.
- **SNR (Signal-to-Noise Ratio):** Signal power over noise power, usually in dB.
- **Sonar:** Sound Navigation and Ranging.
- **SPAD (Single-Photon Avalanche Diode):** Detector sensitive to individual photons.
- **Speckle:** Grainy pattern of laser light on a rough surface, from interference.
- **Spectrometer:** Instrument that measures intensity versus wavelength.
- **Specular reflection:** Mirror-like reflection at equal angles.
- **Stimulated emission:** A photon triggering an excited atom to emit an identical photon.
- **Structured light:** Depth by projecting a known pattern and triangulating.
- **Synchronous detection:** Measuring with the source on and off and subtracting.

### T
- **TCRT5000:** Reflective IR LED/phototransistor proximity sensor.
- **Thonny:** Beginner-friendly Python editor with MicroPython support.
- **TIA (Transimpedance Amplifier):** Op-amp circuit converting current to voltage.
- **Time of flight (ToF):** Measuring distance from a wave's travel time.
- **Timing budget:** Time a ToF sensor spends on one reading.
- **Transducer:** Device converting between electrical and another form of energy.
- **Triangulation:** Finding distance from geometry of angles and a known baseline.
- **Trigger (oscilloscope):** Setting that starts each sweep at a chosen edge so signals hold still.
- **TSOP38238-style receiver:** IR module that detects 38 kHz-modulated light.

### U–V
- **UART (Universal Asynchronous Receiver-Transmitter):** Simple serial link with start and stop bits.
- **Ultrasound:** Sound above about 20 kHz.
- **uv:** Fast Python package and project manager used to run the examples.
- **VBUS:** The Pico pin carrying USB's 5 V.
- **VCSEL (Vertical-Cavity Surface-Emitting Laser):** Diode laser emitting from its top surface; used in ToF sensors.
- **Visible light:** About 400–700 nm.
- **VL53L1X:** ST's Class 1 laser time-of-flight ranging sensor.
- **Voltage divider:** Two resistors that scale a voltage down.

### W–Z
- **Waist ($w_0$):** Narrowest point of a laser beam.
- **Watchdog:** Timer that resets a microcontroller if code stops feeding it.
- **Waterfall:** Scrolling display of successive sonar pings.
- **Wavelength (λ):** Distance between wave crests.
- **Window (FFT):** Taper (e.g. Hann) applied before an FFT to reduce leakage.
- **Wokwi:** Online simulator for Arduino and Pico projects.
- **Wolfram Alpha:** Online computational engine, handy for checking arithmetic.
- **XSHUT:** VL53L1X shutdown pin, used to assign addresses to multiple sensors.

---

## Appendix C: Where to Learn More

### Books
- ***The Art of Electronics*** (Horowitz & Hill, Cambridge): the analog bench reference.
- ***Practical Electronics for Inventors*** (Scherz & Monk, McGraw Hill): friendlier and hands-on.
- ***Make: Electronics*** (Charles Platt): learn by building.
- ***Arduino Cookbook*** (Michael Margolis, O'Reilly): sensor and servo recipes.
- ***Programming the Raspberry Pi Pico/W in MicroPython*** (Simon Monk, McGraw Hill): short and practical.
- ***The Scientist and Engineer's Guide to Digital Signal Processing*** (Steven W. Smith, free at dspguide.com): the clearest DSP intro there is.
- ***Think DSP*** (Allen Downey, Green Tea Press, free): DSP taught with Python.
- ***Optics*** (Eugene Hecht, Pearson): the standard optics text, with the proofs.
- ***Lasers*** (Anthony Siegman, University Science Books): the deep reference.
- ***Kalman and Bayesian Filters in Python*** (Roger Labbe, free Jupyter book on GitHub): fusion with runnable notebooks.
- ***Probabilistic Robotics*** (Thrun, Burgard & Fox, MIT Press): after you outgrow Section 38.

### Official docs and datasheets
- **docs.micropython.org** (the `machine` module pages) and **raspberrypi.com/documentation** (Pico, RP2040 and RP2350 datasheets).
- **docs.arduino.cc** and the Pololu **VL53L1X** Arduino library README on GitHub.
- **ST's VL53L1X datasheet and user manual** (st.com): ranging modes, ROI, timing budget.
- **US FDA laser product pages** (fda.gov) and the **FAA's laser incident pages**: the rules behind Section 21.
- **NumPy and SciPy docs**, especially `scipy.signal`.

### Sites and tools
- **Adafruit Learn** and **SparkFun tutorials:** wiring guides for nearly every module here.
- **Hackaday:** endless sensor projects to steal ideas from.
- **Wokwi:** simulate an Arduino or Pico with an HC-SR04 and a servo in your browser.
- **Falstad Circuit Simulator:** watch op-amps and dividers move in real time.
- **PhET simulations** (University of Colorado): waves, interference and Doppler you can play with.

### YouTube
- **EEVblog:** test gear, oscilloscopes and honest teardowns.
- **GreatScott!:** sensor and electronics projects explained step by step.
- **Andreas Spiess:** microcontrollers, sensors and radio modules, measured carefully.
- **Applied Science:** lasers, optics and lab techniques at a remarkable level.
- **3Blue1Brown:** the Fourier transform, visualized.
- **Steve Mould:** physics you can see, often waves and optics.

### Communities and hands-on
- **r/AskElectronics**, **r/arduino**, **r/raspberry_pi** and the **Arduino** and **MicroPython** forums: ask with a wiring table and code.
- **Your local makerspace or hackerspace:** tools, scopes, mentors, and the laser cutter training you'll want later.
- **Science fairs and robotics clubs** (FIRST and similar): the best excuse to build Part 6 properly.

---

## Appendix D: Answers to the Try It Yourself Problems

Numbered by section.

1. Open-ended. Phone face unlock: IR dot projector → face → IR camera → depth map (Section 32).
2. Unlabeled or "5 mW, no class" devices stay out of projects.
3. (a) 12.9 mm; (b) 28.5 mm; (c) $3.19\times10^{14}$ Hz.
4. Air 3.0 m; fresh water 13.0 m; light goes about 30 cm per ns.
5. (a) $140 \times c/(2 \times 10.525\times10^9) \approx 2.0$ m/s. (b) Wall 15.6 dB, small object 31.1 dB: small object.
6. $R \approx 0.999$. An air sensor on a tank measures the glass or the surface, never inside the water.
7. Prints `[0.   0.25 0.5  0.75 1.  ]`.
8. No; 25 mA is too much for a pin. Use a 2N2222 or logic-level MOSFET.
9. Below about 4.5 V under load, power the servo separately.
10. 100 kΩ → 46.5 (closest), 47 kΩ → 22.4, 120 kΩ → 55.5. At gain 100: about 10 kHz.
11. 20 µA, 0.94 V; about 154 kHz, enough for 115,200 baud.
12. 1 m gives about a 5.8 ms pulse.
13. Typically a few to a few tens of µs. 1 cm one-way ≈ 58 µs round trip.
14. Above 80 kHz. Five channels by rate, but the Pico exposes three general ADC pins. 60 kHz aliases to 40 kHz.
15. $N \ge (12/3)^2 = 16$.
16. Still 241.2 Hz at noise 2.0. With $n = 1024$: 1.95 Hz bins, about 0.012 m/s.
17. The chirp survives more noise and gives a narrower peak.
18. 3.06, 2.33 and 1.32 eV; about $3.3\times10^{15}$ photons/s.
19. Visible: 405–650 nm entries. Invisible beams trigger no blink and hide their reflections.
20. About 12 mm across at 4 m. A wide beam keeps intensity low (Class 1) and reliably hits the target.
21. (a) Class 2: use. (b) 3R: precautions or swap. (c) Class 1: use. (d) Don't use.
22. Ambient raises `on` and `off` equally; the difference stays put unless the amplifier saturates.
23. The window reads mostly whatever is behind it.
24. Most red modules land around 635–660 nm.
25. 3.1 fringes at 650 nm, 3.8 at 532 nm. Drift: warming mounts, laser wavelength drift, air currents.
26. 104 µs, 8.7 µs, 1 µs. 9600 and 115,200 baud work; 1,000,000 doesn't.
27. 3.0 m ambiguity; 1.43, 4.43, 7.43 m. FMCW: 6.0 m.
28. Reads about 3.08 m: 8 cm long.
29. About 3.5 m across. A fish swimming under the boat at 6 m depth reads 6.09 m entering the 20° cone and 6.00 m directly below: that's the arch.
30. $343/(2 \times 4000) \approx 4.3$ cm.
31. About 25°. Spacing $\le 4.3$ mm.
32. 5.0 m/s ≈ 18 km/h.
33. See Section 37's table.
34. Roughly 10–15 s. Shorter settle with small steps, or coarse steps where the map is empty.
35. Outward by about 2.6%: about 8 cm at the far wall.
36. 0.5 °C ≈ 0.09% ≈ 2.6 mm at 3 m.
37. The laser stops at the "glass"; the squared-up board returns a sonar echo.
38. Over-trusting the sonar makes the estimate noisier. Larger $Q$ follows jumps faster but smooths less.
39. Stuck servo, missing thermometer (20 °C default), window crosstalk. Check: compare sweeps, log defaults, flag readings below minimum range.
40. `/ 1.0` doubles every sonar distance; 400 µs latency pushes sonar points out about 69 mm.
