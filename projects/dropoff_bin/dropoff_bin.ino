#include <SPI.h>
#include <MFRC522.h>
#include <Servo.h>

MFRC522 reader(10, 9);
Servo lid;

void setup() {
  Serial.begin(9600);
  SPI.begin();
  reader.PCD_Init();
  lid.attach(5);
  lid.write(0);
}

void loop() {
  if (!Serial.available()) return;
  char command = Serial.read();
  if (command == 'R') {
    if (!reader.PICC_IsNewCardPresent() || !reader.PICC_ReadCardSerial()) {
      Serial.println(F("NONE"));
      return;
    }
    Serial.print(F("CARD "));
    for (byte i = 0; i < reader.uid.size; i++) {
      if (reader.uid.uidByte[i] < 16) Serial.print('0');
      Serial.print(reader.uid.uidByte[i], HEX);
    }
    Serial.println();
    reader.PICC_HaltA();
  } else if (command == 'O' || command == 'C') {
    lid.write(command == 'O' ? 80 : 0);
    Serial.println(command == 'O' ? F("OPEN") : F("CLOSED"));
  }
}
