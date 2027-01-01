/*
  Tabletop vibration event counter — Arduino Uno R3 + SW-420 module.

  Summary: Counts taps and shakes on a table in 10-second windows.
  Needs: Arduino Uno, SW-420 vibration sensor
  Status: No test on a real Arduino recorded yet. Not for use on running machines.

  Wiring: SW-420 VCC -> 5V, GND -> GND, DO -> D2.
  Open Serial Monitor at 9600 baud. Adjust the module's small potentiometer
  until gentle taps are detected without constant triggering. Keep the sensor
  on a desk or cardboard test platform; this is not for attaching to a live
  washer, dryer, or other powered equipment.

  Counts distinct LOW transitions, with a 100 ms lockout to reduce chatter.
  Reports the number of events in each 10-second window and a per-minute
  equivalent. The result is a relative comparison, not calibrated vibration.
*/
const byte sensorPin = 2;
const unsigned long sampleWindowMs = 10000;
const unsigned long debounceMs = 100;
bool previousState = HIGH;
unsigned long lastEventMs = 0;
unsigned long windowStartMs = 0;
unsigned int eventCount = 0;

void setup() {
  pinMode(sensorPin, INPUT_PULLUP);
  Serial.begin(9600);
  windowStartMs = millis();
  Serial.println("Tabletop vibration counter ready.");
  Serial.println("Tap the test surface gently; one window is 10 seconds.");
}

void loop() {
  unsigned long now = millis();
  bool currentState = digitalRead(sensorPin);

  if (previousState == HIGH && currentState == LOW &&
      now - lastEventMs >= debounceMs) {
    eventCount++;
    lastEventMs = now;
  }
  previousState = currentState;

  if (now - windowStartMs >= sampleWindowMs) {
    Serial.print("Events in 10 s: ");
    Serial.print(eventCount);
    Serial.print(" | equivalent per minute: ");
    Serial.println(eventCount * 6);
    eventCount = 0;
    windowStartMs = now;
  }
}
