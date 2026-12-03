"""Run with python station.py COM3, or python station.py --demo."""
import argparse
import re
import sqlite3
import time
import webbrowser
from pathlib import Path


def open_orders(folder):
    folder.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(folder / "orders.sqlite")
    db.execute("""CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY, card TEXT NOT NULL,
        received INTEGER NOT NULL DEFAULT 0)""")
    db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS pending_card
                  ON orders(card) WHERE received = 0""")
    return db


def pending_order(db, card):
    with db:
        db.execute("INSERT OR IGNORE INTO orders(card) VALUES (?)", (card,))
        return db.execute("SELECT id FROM orders WHERE card=? AND received=0",
                          (card,)).fetchone()[0]


def label_file(folder, number):
    path = folder / f"label-{number:05}.html"
    path.write_text(f"""<!doctype html><meta charset="utf-8">
<title>Order {number:05}</title><style>
@page {{margin: 2mm}} body {{font: bold 10pt Arial; margin: 0}}
strong {{display: block; font-size: 16pt}} @media print {{button {{display:none}}}}
</style>WASH &amp; FOLD<strong>#{number:05}</strong>
<button onclick="window.print()">Print label</button>""", encoding="utf-8")
    return path.resolve()


def exchange(board, command):
    board.write(command.encode("ascii"))
    reply = board.readline().decode("ascii").strip()
    if not reply:
        raise RuntimeError("No reply. Check the port and the dropoff_bin sketch.")
    return reply


def run_station(port, demo):
    folder = Path.home() / ("wash-fold-demo" if demo else "wash-fold-station")
    db = open_orders(folder)
    board = None
    try:
        if not demo:
            import serial
            board = serial.Serial(port, 9600, timeout=2)
            time.sleep(2)
            board.reset_input_buffer()
        print("Station files:", folder)
        while True:
            if demo:
                card = input("Demo card ID (or Enter to quit): ").strip().upper()
                if not card:
                    return
            else:
                print("Tap a card. Ctrl+C quits.", flush=True)
                while (reply := exchange(board, "R")) == "NONE":
                    time.sleep(0.15)
                if not re.fullmatch(r"CARD (?:[0-9A-F]{8}|[0-9A-F]{14}|[0-9A-F]{20})", reply):
                    raise RuntimeError(f"Unexpected reader response: {reply}")
                card = reply.split()[1]
            number = pending_order(db, card)
            path = label_file(folder, number)
            print(f"Order #{number:05}. Open {path} and click Print label.")
            webbrowser.open(path.as_uri())
            if input("After attaching the sticker, type OPEN (Enter to pause): ").strip().upper() != "OPEN":
                continue
            if board and exchange(board, "O") != "OPEN":
                raise RuntimeError("Lid did not acknowledge the open command.")
            answer = input("Place bag inside, clear lid, then type DONE. Enter to pause: ")
            if board and exchange(board, "C") != "CLOSED":
                raise RuntimeError("Lid did not acknowledge the close command.")
            if answer.strip().upper() == "DONE":
                with db:
                    db.execute("UPDATE orders SET received=1 WHERE id=?", (number,))
                print(f"Bag #{number:05} received.")
    finally:
        if board:
            board.close()
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("port", nargs="?", help="Arduino port such as COM3")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    if not args.demo and not args.port:
        parser.error("Supply a port or --demo")
    try:
        run_station(args.port, args.demo)
    except KeyboardInterrupt:
        print("Station stopped. Any unfinished order can be resumed with the same card.")
