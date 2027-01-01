"""Laundry cart availability audit for attendants. Python 3, standard library only.

Summary: Shows how often a laundromat runs out of free carts during a shift.
Needs: Python only
Status: The built-in example gives the expected answer. No count from a real shift recorded yet.

Count free carts every five minutes during one shift. Enter one count per
observation in order, including actual zeros. Use a separate run for each
uninterrupted observation period. Each count describes a snapshot in time.

From this folder, test with: python3 cart_audit.py 3 0 0 1 0 2
Expect 3 of 6 checks empty (50.0%) and the longest empty streak at checks 2-3.
Field test: repeat for 12 checks at the store and compare with a paper tally.
"""

import argparse


def summarize(counts):
    empty = 0
    streak = 0
    longest = 0
    end = 0
    for check, count in enumerate(counts, start=1):
        if count == 0:
            empty += 1
            streak += 1
            if streak > longest:
                longest = streak
                end = check
        else:
            streak = 0
    return empty, longest, end


def main():
    parser = argparse.ArgumentParser(description="Summarize counts of available laundry carts.")
    parser.add_argument("counts", type=int, nargs="+", help="free carts at each check")
    args = parser.parse_args()
    if any(count < 0 for count in args.counts):
        parser.error("Cart counts must be zero or greater.")
    empty, longest, end = summarize(args.counts)
    total = len(args.counts)
    print(f"No free carts at {empty} of {total} checks ({100 * empty / total:.1f}%).")
    if longest:
        start = end - longest + 1
        print(f"Longest empty streak: {longest} consecutive checks (checks {start}-{end}).")
    else:
        print("A cart was available at every check.")


if __name__ == "__main__":
    main()
