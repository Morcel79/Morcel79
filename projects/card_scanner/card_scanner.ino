#include <SPI.h>
#include <MFRC522.h>
#include <EEPROM.h>

MFRC522 reader(10, 9);
const byte green = 4, red = 3, slotCount = 3, valid = 0xA7;
bool enrolling = false;

// Two copies per slot. Commit the new copy only after its payload is written.
struct Card {
  byte generation, length, uid[10];
  uint32_t count;
};

int loadCard(byte slot, Card &card);
void saveCard(byte slot, int previous, Card &card);

int address(byte slot, byte copy) {
  return (2 * slot + copy) * (1 + sizeof(Card));
}

int loadCard(byte slot, Card &card) {
  int newest = -1;
  for (byte copy = 0; copy < 2; copy++) {
    int addr = address(slot, copy);
    if (EEPROM.read(addr) != valid) continue;
    Card candidate;
    EEPROM.get(addr + 1, candidate);
    if (newest < 0 || byte(candidate.generation - card.generation) == 1) {
      card = candidate;
      newest = copy;
    }
  }
  return newest;
}

void saveCard(byte slot, int previous, Card &card) {
  int addr = address(slot, previous == 0 ? 1 : 0);
  card.generation++;
  EEPROM.update(addr, 0);
  EEPROM.put(addr + 1, card);
  EEPROM.update(addr, valid);
}

void signalResult(bool ok) {
  byte pin = ok ? green : red;
  digitalWrite(pin, HIGH);
  delay(350);
  digitalWrite(pin, LOW);
}

void scan() {
  bool add = enrolling;
  enrolling = false;
  byte size = reader.uid.size;
  Serial.print(F("UID "));
  for (byte i = 0; i < size; i++) {
    if (reader.uid.uidByte[i] < 16) Serial.print('0');
    Serial.print(reader.uid.uidByte[i], HEX);
  }
  Serial.print(' ');
  int empty = -1;
  for (byte slot = 0; slot < slotCount; slot++) {
    Card card = {};
    int copy = loadCard(slot, card);
    if (copy < 0) {
      if (empty < 0) empty = slot;
    } else if (size == card.length && !memcmp(card.uid, reader.uid.uidByte, size)) {
      if (!add && card.count < 0xFFFFFFFFUL) {
        card.count++;
        saveCard(slot, copy, card);
      }
      Serial.print(add ? F("already enrolled; count ") : F("approved; count "));
      Serial.println(card.count);
      signalResult(true);
      return;
    }
  }
  if (add && empty >= 0) {
    Card card = {};
    card.length = size;
    memcpy(card.uid, reader.uid.uidByte, size);
    saveCard(empty, -1, card);
    Serial.println(F("enrolled; count 0"));
    signalResult(true);
  } else {
    Serial.println(add ? F("three slots full") : F("unrecognized"));
    signalResult(false);
  }
}

void setup() {
  Serial.begin(9600);
  SPI.begin();
  reader.PCD_Init();
  pinMode(green, OUTPUT);
  pinMode(red, OUTPUT);
  Serial.println(F("Send + then tap to enroll; send - to cancel."));
}

void loop() {
  if (Serial.available()) {
    char command = Serial.read();
    if (command == '+') {
      enrolling = true;
      Serial.println(F("Tap one card to enroll."));
    }
    if (command == '-') enrolling = false;
  }
  if (reader.PICC_IsNewCardPresent() && reader.PICC_ReadCardSerial()) {
    reader.PICC_HaltA(); // A held card stays quiet until removed.
    scan();
  }
}
