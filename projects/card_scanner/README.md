# Three-card tap counter

- Summary: Recognizes up to three RFID cards and counts each one's taps.
- Needs: Arduino Uno, RC522 card reader, level shifter, two LEDs, two 330 ohm resistors
- Status: An early build told real cards apart, but its lights did not respond. No later test recorded yet.

| RC522 pin | Uno R3 connection |
|---|---|
| 3.3V / GND | 3.3V / GND |
| SDA (SS) | D10 through 5V-to-3.3V logic level shifting |
| SCK | D13 through level shifting |
| MOSI | D11 through level shifting |
| MISO | D12 |
| RST | D9 through level shifting |
| IRQ | Leave disconnected |

Use a level shifter suitable for SPI on the four Uno outputs. Install **MFRC522 by GithubCommunity** in Arduino IDE Library Manager. [Reader library and pin reference](https://github.com/miguelbalboa/rfid)

Connect D4 through a 330 Ω resistor to the green LED’s long leg. Connect its short leg to GND. Repeat with D3, a second resistor, and the red LED. Change the green and red pin constants if needed.

1. Upload [card_scanner.ino](card_scanner.ino) to an Uno R3 and open Serial Monitor at 9600 baud.
2. Send **+**, then tap one card. Repeat for up to three cards. Enrollment starts its count at zero. Send **-** to cancel a pending enrollment.
3. Remove and tap again. Green means approved. Serial Monitor displays the UID and that card’s count. A held card should produce one event. An unknown card flashes red.
4. Unplug and reconnect. Tap the same card and check that its count increases from the previous value.

The sketch uses the first part of onboard EEPROM. Use a board with unused EEPROM in this range. Each slot keeps two alternating records so an interrupted update can fall back to the previous count. Card IDs are identifiers for this demo, not secure credentials.
