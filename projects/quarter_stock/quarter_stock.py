"""Estimate the chance the change machine runs out of quarters on a weekend.

Reads the quarters used on past weekends, resamples them thousands of times,
and shows the chance of running out at each stocking level.

From this folder run:
    python3 quarter_stock.py sample.csv
    python3 quarter_stock.py weekends.csv --risk 15

sample.csv is made up. See README.md for how to record real weekends.
Needs only the Python standard library.
"""
import argparse
import csv
import math
import random
import statistics

ROLL = 40  # Quarters in a $10 roll.
UNKNOWN = math.inf  # Demand on a weekend that ran out: more than we could count.


def read_weekends(path):
    """Return quarters wanted per weekend, UNKNOWN where the machine ran out."""
    demand = []
    seen = set()
    with open(path, newline="", encoding="utf-8-sig") as file:
        rows = csv.DictReader(file)
        missing = {"weekend", "quarters_used", "ran_out"} - set(rows.fieldnames or [])
        if missing:
            raise ValueError(f"Missing column: {', '.join(sorted(missing))}")
        for row in rows:
            where = f"Line {rows.line_num}"
            weekend = (row["weekend"] or "").strip()
            used = (row["quarters_used"] or "").strip()
            ran_out = (row["ran_out"] or "").strip().lower()
            if not weekend or weekend in seen:
                raise ValueError(f"{where}: each weekend needs its own date.")
            if not used.isdecimal():
                raise ValueError(f"{where}: quarters_used must be a whole number.")
            if ran_out not in ("yes", "no"):
                raise ValueError(f"{where}: ran_out must be yes or no.")
            seen.add(weekend)
            demand.append(UNKNOWN if ran_out == "yes" else int(used))
    if sum(value != UNKNOWN for value in demand) < 2:
        raise ValueError("Need at least 2 weekends when the machine did not run out.")
    return demand


def stock_levels(demand, step=None):
    """Return evenly spaced levels that cover every known weekend."""
    known = [value for value in demand if value != UNKNOWN]
    low, high = min(known), max(known)
    if step is None:  # About ten rows, in whole rolls.
        step = max(1, math.ceil((high - low) / 10 / ROLL)) * ROLL
    return list(range(low // step * step, math.ceil(high / step) * step + 1, step))


def resample(demand, levels, trials, rng):
    """Return (average, low, high) chance of running out for each level.

    Each trial draws a new set of weekends, with repeats allowed, and finds the
    share that needed more than the stock. Low to high holds the middle 90%.
    """
    shares = [[] for _ in levels]
    for _ in range(trials):
        draw = rng.choices(demand, k=len(demand))
        for level, found in zip(levels, shares):
            found.append(sum(value > level for value in draw) / len(draw))
    results = []
    for found in shares:
        found.sort()
        results.append((sum(found) / trials, found[int(trials * 0.05)],
                        found[int(trials * 0.95)]))
    return results


def cautious_chance(demand, level):
    """Count the coming weekend as one more that could run out.

    Resampling says 0% above the busiest weekend on record. But if weekends are
    alike, the next one has a 1 in n + 1 chance of being the busiest yet.
    """
    return (sum(value > level for value in demand) + 1) / (len(demand) + 1)


def pick_level(demand, levels, risk):
    """Return the lowest level whose cautious chance is within risk, or None."""
    for level in levels:
        if cautious_chance(demand, level) <= risk:
            return level
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", help="CSV with weekend, quarters_used, ran_out")
    parser.add_argument("--risk", type=float, default=10,
                        help="acceptable chance of running out, in percent (default 10)")
    parser.add_argument("--step", type=int, help="quarters between stocking levels")
    parser.add_argument("--trials", type=int, default=5000, help="resamples (default 5000)")
    parser.add_argument("--seed", type=int, default=1, help="same seed, same result")
    args = parser.parse_args()
    if not 0 < args.risk < 100:
        parser.error("Risk must be between 0 and 100 percent.")
    if args.step is not None and args.step <= 0:
        parser.error("Step must be greater than zero.")
    if args.trials < 100:
        parser.error("Use at least 100 trials.")
    try:
        demand = read_weekends(args.file)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    levels = stock_levels(demand, args.step)
    results = resample(demand, levels, args.trials, random.Random(args.seed))
    print(f"{len(demand)} weekends, resampled {args.trials} times\n")
    print("Quarters    Cash  Runs out   90% range  Cautious  Left over")
    for level, (chance, low, high) in zip(levels, results):
        spare = statistics.median(max(level - value, 0) for value in demand)
        cash, left = f"${level / 4:,.0f}", f"${spare / 4:,.0f}"
        print(f"{level:8} {cash:>7} {chance:9.0%} {low:5.0%}-{high:<5.0%}"
              f"{cautious_chance(demand, level):9.0%} {left:>10}  {'#' * round(chance * 20)}")

    ran_out = demand.count(UNKNOWN)
    if ran_out:
        print(f"\nRan out on {ran_out} recorded weekend(s). Nobody knows how many more quarters"
              "\nwere wanted, so each one counts as running out at every level.")
    level = pick_level(demand, levels, args.risk / 100)
    if level is not None:
        print(f"\nFor a cautious risk of {args.risk:g}% or less: {level} quarters (${level / 4:,.0f}).")
    else:
        lowest = cautious_chance(demand, levels[-1])
        print(f"\nThese weekends can't support a {args.risk:g}% risk. The lowest they can show"
              f" is {lowest:.0%}.\nRecord more weekends or accept more risk.")


if __name__ == "__main__":
    main()
