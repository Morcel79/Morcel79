# Scan-to-label wash-and-fold bin

This tabletop prototype takes one bag per order. Each tap can start an order or resume an unfinished one for that card. The station accepts any compatible demo card. It stores the card-to-order match locally on the computer; only the order number appears on the sticker. The customer attaches the sticker before the model lid opens.

## Try the label without wiring anything

Download this project. From its folder on a computer with Python 3.9 or newer, run:

```sh
python station.py --demo
```

Enter a pretend card ID such as TEST1. In the browser, click **Print label**, choose your sticker printer and its installed label size, and check the preview. Attach the sticker to a bag and type **OPEN** in the terminal. Type **DONE** after the bag is in. Demo mode simulates the reader and lid. If printing fails or you cancel, leave the order pending by pressing Enter at the OPEN prompt. Use the same card to reprint the same number. Select printing at 100% or scale to fit your stock. A printer with a proprietary phone app may need a model-specific connection.

## Connect the physical prototype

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

Use a lightweight cardboard lid. Connect the micro servo signal to D5; power it from a regulated 5V servo supply and connect its ground to Uno GND. Check travel with the horn detached first. Install Servo and upload [dropoff_bin.ino](dropoff_bin.ino). Close Serial Monitor so the station can use the USB port.

```sh
python -m pip install pyserial
python -m serial.tools.list_ports
python station.py COM3
```

Replace COM3 with the port shown for your Uno. Use one station process per bin. Tap and remove the card, print, attach the label, then type **OPEN**. After dropping the bag, clear the lid and type **DONE** to close it and mark the order received. The program relies on that confirmation; the model has no bag sensor. If interrupted, check the bin and existing label before resuming with the same card.

## Find an order

The terminal prints the storage folder at startup. Open its **orders.sqlite** in a SQLite viewer and look up the printed number in the **orders** table. The **card** column identifies the card and **received** is 1 after confirmation. A repeat customer gets a new number for their next bag. Demo records are stored separately. Keep this local folder off GitHub.
