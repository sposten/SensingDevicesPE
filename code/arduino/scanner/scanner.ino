// Scanning rangefinder firmware: Arduino Uno R3/R4 (5 V logic).
// Libraries (Library Manager): "VL53L1X" by Pololu, "Servo",
// "OneWire", "DallasTemperature".
// Prints: angle_deg,tof_mm,echo_us,temp_c   (-1 = no reading)
#include <Wire.h>
#include <Servo.h>
#include <VL53L1X.h>
#include <OneWire.h>
#include <DallasTemperature.h>

const int SERVO_PIN = 9, TRIG_PIN = 7, ECHO_PIN = 6, TEMP_PIN = 4;
const int STEP = 2, SETTLE_MS = 80;

Servo servo;
VL53L1X tof;
OneWire oneWire(TEMP_PIN);
DallasTemperature temps(&oneWire);
long sweep = 0;

long echoMicros() {
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);                       // 10 us trigger pulse
  digitalWrite(TRIG_PIN, LOW);
  unsigned long t = pulseIn(ECHO_PIN, HIGH, 30000UL);  // 0 on timeout
  return t ? (long)t : -1;
}

int tofMillimetres() {
  int mm = tof.readSingle();                   // fresh reading after servo settles
  if (tof.timeoutOccurred() || tof.ranging_data.range_status != VL53L1X::RangeValid)
    return -1;
  return mm;
}

void setup() {
  Serial.begin(115200);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  servo.attach(SERVO_PIN, 500, 2500);
  Wire.begin();
  Wire.setClock(400000);
  tof.setTimeout(500);
  if (!tof.init()) {
    Serial.println("#error VL53L1X not found");
    while (true) {}
  }
  tof.setDistanceMode(VL53L1X::Long);
  tof.setMeasurementTimingBudget(50000);       // 50 ms per single-shot reading
  temps.begin();
}

void reading(int angle, float tempC) {
  servo.write(angle);
  delay(SETTLE_MS);
  Serial.print(angle);         Serial.print(',');
  Serial.print(tofMillimetres()); Serial.print(',');
  Serial.print(echoMicros());  Serial.print(',');
  Serial.println(tempC, 1);
}

void loop() {
  sweep++;
  temps.requestTemperatures();                 // blocks ~750 ms at 12 bits
  float tempC = temps.getTempCByIndex(0);
  if (tempC == DEVICE_DISCONNECTED_C) tempC = 20.0;
  Serial.print("#sweep ");
  Serial.println(sweep);
  if (sweep % 2) for (int a = 0; a <= 180; a += STEP) reading(a, tempC);
  else           for (int a = 180; a >= 0; a -= STEP) reading(a, tempC);
}
