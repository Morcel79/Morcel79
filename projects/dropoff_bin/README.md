# Scan-to-label wash-and-fold bin

- Summary: Matches a laundry bag to a customer's card, prints a numbered label and tracks turnaround time.
- Needs: Python for the demo. The full model adds an Arduino Uno, RC522 card reader, level shifter, servo and label printer
- Status: Order tracking tested in demo mode with made-up orders. No test on a real Arduino recorded yet.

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

## Track turnaround times

Typing **DONE** records when the bag was received. Leave the station running and use a second terminal in the same folder for the other steps, with the number from the sticker:

```sh
python station.py --ready 12
python station.py --picked-up 12
python station.py --report
```

Add `--demo` to each command to use the demo orders instead. Mark a bag ready as soon as it is folded, because the report measures from received to ready.

The report gives the time that covered half of the bags, the time that covered 9 out of 10, and the slowest bag. It does not give an average, which can hide slow bags. The 9-out-of-10 time appears once 20 bags are finished, and it is still a rough estimate at that size. Bags that are not ready yet are listed separately. If many are waiting, the times look better than they really are.

Orders from before this feature are kept, but the report skips them because their received time is unknown. If you mark the wrong bag, clear its **ready_at** or **picked_up_at** value to NULL in a SQLite viewer.

## Find an order

The terminal prints the storage folder at startup. Open its **orders.sqlite** in a SQLite viewer and look up the printed number in the **orders** table. The **card** column identifies the card and **received** is 1 after confirmation. **received_at**, **ready_at** and **picked_up_at** hold the times in UTC. A repeat customer gets a new number for their next bag. Demo records are stored separately. Keep this local folder off GitHub.
