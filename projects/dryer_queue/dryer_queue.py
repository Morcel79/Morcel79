"""Estimate when the next customer can start drying a load.

Summary: Estimates when the next laundromat customer can start a dryer.
Needs: Python only
Status: The built-in example gives the expected answer. No comparison with real waits recorded yet.

Requires Python 3 only. From this folder, try:
    python dryer_queue.py --dryers 0 12 --queue 20 15 10
Expected start times for the waiting loads: 0, 12, 20 minutes.
A new arrival could start in 27 minutes on dryer 2.

Enter minutes until each usable, interchangeable dryer becomes free (0 for
idle). Omit unavailable machines. After --queue, enter one estimated drying
duration per waiting load, oldest first. Leave out --queue if nobody is
waiting. Each load takes one dryer; the estimate assumes immediate transfers.

Floor test: make five predictions with a timer and a paper tally. Compare each
prediction with the actual wait. Record extra drying time or late unloading
beside any large error. No customer names or machine connections are needed.
"""
import argparse
import heapq


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dryers", required=True, type=int, nargs="+",
                        help="minutes remaining per usable dryer, numbered by position in this list")
    parser.add_argument("--queue", type=int, nargs="*", default=[],
                        help="estimated cycle minutes for each waiting load")
    args = parser.parse_args()
    if any(minutes < 0 for minutes in args.dryers):
        parser.error("Dryer times must be zero or greater.")
    if any(minutes <= 0 for minutes in args.queue):
        parser.error("Waiting loads need a positive cycle duration.")

    # Earliest available dryer first. Ties use the lower position in the input.
    available = [(minutes, position) for position, minutes in enumerate(args.dryers, 1)]
    heapq.heapify(available)
    for load, duration in enumerate(args.queue, 1):
        start, dryer = available[0]
        print(f"Load {load}: dryer {dryer}, starts in {start} min")
        heapq.heapreplace(available, (start + duration, dryer))

    wait, dryer = available[0]
    print(f"Next arrival: dryer {dryer}, starts in {wait} min")


if __name__ == "__main__":
    main()
