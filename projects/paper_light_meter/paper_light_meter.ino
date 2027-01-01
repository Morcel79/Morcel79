/*
  Paper light meter for Arduino Uno R3

  Summary: Compares how much light gets through different papers.
  Needs: Arduino Uno, photoresistor, 10k ohm resistor, flashlight
  Status: No test on a real Arduino recorded yet.
  Compare how much light reaches a photoresistor through different papers.

  Connect 5V -> photoresistor -> A0 -> 10k ohm resistor -> GND.
  Aim a steady flashlight at the sensor inside a cardboard tube. Leave a
  slot for paper. Keep the light, sensor and tube fixed between readings.
  Upload this sketch and open Serial Monitor at 9600 baud.
  Cover the slot completely with opaque card and send d (dark).
  Clear the slot and send b (bright). Insert paper, then send r (read).
  Allow the sensor to settle before each command. Send d to recalibrate.

  Bench test: after calibration, read the opaque card and the empty slot
  again. Aim for 0 +/- 5 and 100 +/- 5 respectively. Take three readings
  each for one and two sheets. Compare their ranges. The scale is relative
  sensor response; a photoresistor divider is nonlinear, so this is not
  a calibrated measurement of optical transmittance.
*/
int darkReading = -1;
int brightReading = -1;

int sampleLight() {
  long sum = 0;
  for (int i = 0; i < 16; i++) {
    sum += analogRead(A0);
    delay(5);
  }
  return (sum + 8) / 16;
}

void setup() {
  Serial.begin(9600);
  Serial.println("Cover slot: d. Clear slot: b. Measure: r.");
}

void loop() {
  if (!Serial.available()) return;
  char command = Serial.read();
  if (command == 'd') {
    darkReading = sampleLight();
    brightReading = -1;
    Serial.println("Dark saved. Clear slot and send b.");
  } else if (command == 'b') {
    if (darkReading < 0) {
      Serial.println("Set dark first with d.");
      return;
    }
    int reading = sampleLight();
    if (reading - darkReading < 50) {
      brightReading = -1;
      Serial.println("Low contrast. Check wiring and light, then retry b.");
      return;
    }
    brightReading = reading;
    Serial.println("Ready. Insert sample and send r.");
  } else if (command == 'r') {
    if (brightReading < 0) {
      Serial.println("Calibrate with d then b.");
      return;
    }
    // Leave values outside 0-100 visible so lighting drift is apparent.
    float relative = 100.0 * (sampleLight() - darkReading) / (brightReading - darkReading);
    Serial.print("Relative light (dark=0, clear=100): ");
    Serial.println(relative, 1);
  }
}
