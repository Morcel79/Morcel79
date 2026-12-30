"""Run with python station.py COM3, or python station.py --demo.

From a second terminal, use --ready 12, --picked-up 12 or --report.
Add --demo to those commands to use the demo orders.
"""
import argparse
import math
import re
import sqlite3
import time
import webbrowser
from datetime import datetime, timezone
from pathlib import Path

TIME_COLUMNS = ("received_at", "ready_at", "picked_up_at")
ENOUGH_BAGS = 20  # Fewer finished bags than this is too few to base a promise on.


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def open_orders(folder):
    folder.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(folder / "orders.sqlite")
    db.execute("""CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY, card TEXT NOT NULL,
        received INTEGER NOT NULL DEFAULT 0)""")
    db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS pending_card
                  ON orders(card) WHERE received = 0""")
    # Databases made before times were recorded keep their orders; old times stay empty.
    existing = {row[1] for row in db.execute("PRAGMA table_info(orders)")}
    for column in TIME_COLUMNS:
        if column not in existing:
            db.execute(f"ALTER TABLE orders ADD COLUMN {column} TEXT")
    return db


def pending_order(db, card):
    with db:
        db.execute("INSERT OR IGNORE INTO orders(card) VALUES (?)", (card,))
        return db.execute("SELECT id FROM orders WHERE card=? AND received=0",
                          (card,)).fetchone()[0]


def mark_ready(db, number):
    row = db.execute("SELECT received, received_at, ready_at, picked_up_at FROM orders WHERE id=?",
                     (number,)).fetchone()
    if row is None:
        return f"There is no order #{number:05}."
    received, received_at, ready_at, picked_up_at = row
    if not received:
        return f"Bag #{number:05} has not been received yet."
    if picked_up_at:
        return f"Bag #{number:05} was already picked up. Nothing changed."
    if ready_at:
        return f"Bag #{number:05} was already marked ready. The first time was kept."
    time_ready = now()
    with db:
        db.execute("UPDATE orders SET ready_at=? WHERE id=?", (time_ready, number))
    if not received_at:
        return f"Bag #{number:05} is ready. Its received time is unknown, so the report skips it."
    return f"Bag #{number:05} is ready after {duration(seconds_between(received_at, time_ready))}."


def mark_picked_up(db, number):
    row = db.execute("SELECT received, ready_at, picked_up_at FROM orders WHERE id=?",
                     (number,)).fetchone()
    if row is None:
        return f"There is no order #{number:05}."
    received, ready_at, picked_up_at = row
    if not received:
        return f"Bag #{number:05} has not been received yet."
    if picked_up_at:
        return f"Bag #{number:05} was already picked up. The first time was kept."
    with db:
        db.execute("UPDATE orders SET picked_up_at=? WHERE id=?", (now(), number))
    if not ready_at:
        return f"Bag #{number:05} picked up. It was never marked ready, so the report skips it."
    return f"Bag #{number:05} picked up."


def seconds_between(start, end):
    return (datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds()


def duration(seconds):
    """Round up, so a stated time is never shorter than the real one."""
    minutes = math.ceil(seconds / 60)
    if minutes < 60:
        return f"{minutes} min"
    return f"{math.ceil(seconds / 360) / 10:.1f} hours"


def percentile(ordered, percent):
    """Smallest recorded time that covers at least this percent of the bags."""
    return ordered[math.ceil(len(ordered) * percent / 100) - 1]


def report(db):
    times = sorted(seconds_between(*row) for row in db.execute(
        "SELECT received_at, ready_at FROM orders "
        "WHERE received_at IS NOT NULL AND ready_at IS NOT NULL"))
    waiting = [row[0] for row in db.execute(
        "SELECT received_at FROM orders WHERE received_at IS NOT NULL "
        "AND ready_at IS NULL AND picked_up_at IS NULL")]
    skipped = db.execute(
        "SELECT COUNT(*) FROM orders WHERE received=1 AND (received_at IS NULL "
        "OR (ready_at IS NULL AND picked_up_at IS NOT NULL))").fetchone()[0]
    lines = [f"Bags with a turnaround time: {len(times)}"]
    if times:
        lines.append(f"Half were ready within {duration(percentile(times, 50))}.")
        if len(times) >= ENOUGH_BAGS:
            lines.append(f"9 out of 10 were ready within {duration(percentile(times, 90))}.")
        else:
            lines.append(f"The 9-out-of-10 time appears after {ENOUGH_BAGS} bags.")
        lines.append(f"The slowest took {duration(times[-1])}.")
    if waiting:
        lines.append(f"Not ready yet: {len(waiting)}. The oldest has waited "
                     f"{duration(seconds_between(min(waiting), now()))}. "
                     "These are not in the times above.")
    if skipped:
        lines.append(f"Skipped because a time is missing: {skipped}")
    return "\n".join(lines)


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


def station_folder(demo):
    return Path.home() / ("wash-fold-demo" if demo else "wash-fold-station")


def run_station(port, demo):
    folder = station_folder(demo)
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
                    db.execute("UPDATE orders SET received=1, received_at=? WHERE id=?",
                               (now(), number))
                print(f"Bag #{number:05} received.")
    finally:
        if board:
            board.close()
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("port", nargs="?", help="Arduino port such as COM3")
    parser.add_argument("--demo", action="store_true")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--ready", type=int, metavar="ORDER", help="mark a bag ready")
    action.add_argument("--picked-up", type=int, metavar="ORDER", help="mark a bag picked up")
    action.add_argument("--report", action="store_true", help="show turnaround times")
    args = parser.parse_args()
    if args.report or args.ready is not None or args.picked_up is not None:
        orders = open_orders(station_folder(args.demo))
        if args.report:
            print(report(orders))
        elif args.ready is not None:
            print(mark_ready(orders, args.ready))
        else:
            print(mark_picked_up(orders, args.picked_up))
        orders.close()
        parser.exit()
    if not args.demo and not args.port:
        parser.error("Supply a port or --demo")
    try:
        run_station(args.port, args.demo)
    except KeyboardInterrupt:
        print("Station stopped. Any unfinished order can be resumed with the same card.")
