#include <Servo.h>

const byte triggerPin = 7, echoPin = 8, servoPin = 5;
const int openDistanceCm = 25, stayOpenDistanceCm = 35;
const unsigned long closeDelayMs = 2000;
Servo door;
bool isOpen = false;
unsigned long lastSeen = 0;

void setup() {
  pinMode(triggerPin, OUTPUT);
  pinMode(echoPin, INPUT);
  door.attach(servoPin);
  door.write(0);
}

void loop() {
  digitalWrite(triggerPin, LOW);
  delayMicroseconds(2);
  digitalWrite(triggerPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(triggerPin, LOW);
  unsigned long echoUs = pulseIn(echoPin, HIGH, 25000);
  int distanceCm = echoUs / 58;
  int threshold = isOpen ? stayOpenDistanceCm : openDistanceCm;
  if (echoUs && distanceCm <= threshold) {
    lastSeen = millis();
    if (!isOpen) {
      door.write(80);
      isOpen = true;
    }
  } else if (isOpen && millis() - lastSeen >= closeDelayMs) {
    door.write(0);
    isOpen = false;
  }
  delay(65);
}
