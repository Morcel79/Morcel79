// Summary: Turns on a light when a detergent shelf is running low.
// Needs: Arduino Uno, HC-SR04 distance sensor
// Status: No test on a real Arduino recorded yet.
// Uno R3: HC-SR04 VCC to 5V, GND to GND, TRIG to D9, ECHO to D10.
// Set the cutoff halfway between readings with two and three boxes.
// The sensor sits behind the slider: fewer boxes means a longer distance.
const int triggerPin = 9;
const int echoPin = 10;
const float lowStockCm = 15.0;

void setup() {
  Serial.begin(9600);
  pinMode(triggerPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(triggerPin, LOW);
  delayMicroseconds(2);
  digitalWrite(triggerPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(triggerPin, LOW);
  unsigned long echoUs = pulseIn(echoPin, HIGH, 30000UL);
  if (echoUs == 0) {
    Serial.println("No echo. Check slider alignment.");
  } else {
    float distanceCm = echoUs * 0.0343 / 2;
    Serial.print(distanceCm);
    Serial.println(" cm");
    digitalWrite(LED_BUILTIN, distanceCm >= lowStockCm ? HIGH : LOW);
  }
  delay(250);
}
