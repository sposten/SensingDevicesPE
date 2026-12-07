# Scanning rangefinder firmware: Raspberry Pi Pico / Pico 2, MicroPython.
# Needs vl53l1x.py (MIT, github.com/drakxtwo/vl53l1x_pico) copied to the board.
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
        return 20.0                        # no sensor: assume 20 C, say so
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
