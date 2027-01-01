/*
  Tap tempo meter for an Uno R3. A musician or dancer can tap a beat to
  estimate its tempo using the average of the last four tap intervals.

  Summary: Shows the tempo, in beats per minute, as you tap a button.
  Needs: Arduino Uno, push button
  Status: No test on a real Arduino recorded yet.

  Setup: connect a momentary button between D2 and GND (use opposite
  switch contacts). The internal pull-up supplies the idle HIGH level.
  Open this sketch in Arduino IDE, select Arduino Uno, upload over USB,
  then open Serial Monitor at 9600 baud.

  Bench test: tap along to a 120 BPM metronome for ten beats. After five
  taps aim for 115-125 BPM. Hold the button down: no extra beats should
  appear. Pause over two seconds: the next tap starts a new measurement.
*/
#include <stdint.h>

const byte buttonPin = 2;
bool rawPressed = false;
bool stablePressed = false;
uint32_t lastChange = 0;
bool haveTap = false;
uint32_t lastTap = 0;
uint16_t intervals[4];
byte count = 0;
byte nextSlot = 0;

void recordTap(uint32_t now) {
  uint32_t elapsed = now - lastTap;
  lastTap = now;
  if (!haveTap || elapsed > 2000) {
    haveTap = true;
    count = 0;
    nextSlot = 0;
    Serial.println("First beat");
    return;
  }
  intervals[nextSlot] = elapsed;
  nextSlot = (nextSlot + 1) % 4;
  if (count < 4) count++;
  uint32_t total = 0;
  for (byte i = 0; i < count; i++) total += intervals[i];
  Serial.print("BPM ");
  Serial.println(60000.0 * count / total, 1);
}

void setup() {
  pinMode(buttonPin, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  uint32_t now = millis();
  bool pressed = digitalRead(buttonPin) == LOW;
  if (pressed != rawPressed) {
    rawPressed = pressed;
    lastChange = now;
  }
  if (now - lastChange >= 25 && rawPressed != stablePressed) {
    stablePressed = rawPressed;
    if (stablePressed) recordTap(now);
  }
}
