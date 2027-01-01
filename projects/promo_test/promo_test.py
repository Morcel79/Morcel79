"""Plan a fair promotion test, then check whether the result could be luck.

From this folder run:
    python3 promo_test.py plan --average 100 --spread 20 --lift 10
    python3 promo_test.py check sample_days.csv

plan says how many weeks you need before you start. check compares promotion
days with normal days of the same weekday. See README.md for how to run the test.
"""
import argparse
import csv
import math
import random
from statistics import NormalDist, mean

SHUFFLES = 10000
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def days_needed(spread, change, chance=0.8, false_alarm=0.05):
    """Days per group to notice a real change this often (two-sided z formula)."""
    z = NormalDist().inv_cdf
    return math.ceil(2 * ((z(1 - false_alarm / 2) + z(chance)) * spread / change) ** 2)


def read_days(path):
    """Return {weekday: {"promo": [...], "normal": [...]}} from the CSV."""
    table = {}
    with open(path, newline="", encoding="utf-8-sig") as file:
        rows = csv.DictReader(file)
        if not {"weekday", "promo", "count"} <= set(rows.fieldnames or ()):
            raise ValueError("The first line must be: weekday,promo,count")
        for line, row in enumerate(rows, start=2):
            day = (row["weekday"] or "").strip()[:3].title()
            promo = (row["promo"] or "").strip().lower()
            try:
                count = float(row["count"])
            except (TypeError, ValueError):
                count = math.nan
            if day not in DAYS or promo not in ("yes", "no") or not (math.isfinite(count) and count >= 0):
                raise ValueError(f"Line {line}: use a weekday, yes or no, and a count of 0 or more.")
            group = table.setdefault(day, {"promo": [], "normal": []})
            group["promo" if promo == "yes" else "normal"].append(count)
    return table


def difference(groups):
    """Average promo-minus-normal gap within each weekday, weighted by its days."""
    total = sum(len(promo) + len(normal) for promo, normal in groups)
    return sum((mean(promo) - mean(normal)) * (len(promo) + len(normal))
               for promo, normal in groups) / total


def luck(groups, shuffles=SHUFFLES, seed=1):
    """Share of random relabelings with a gap at least as big, in either direction."""
    rng = random.Random(seed)
    real = abs(difference(groups))
    pools = [(promo + normal, len(promo)) for promo, normal in groups]
    hits = 0
    for _ in range(shuffles):
        mixed = []
        for pool, size in pools:
            rng.shuffle(pool)
            mixed.append((pool[:size], pool[size:]))
        hits += abs(difference(mixed)) >= real - 1e-9
    return (hits + 1) / (shuffles + 1)  # The real labels count as one arrangement.


def check(path):
    table = read_days(path)
    usable = {day: g for day, g in table.items() if g["promo"] and g["normal"]}
    skipped = [day for day in DAYS if day in table and day not in usable]
    if not usable:
        raise ValueError("No weekday has both promotion days and normal days to compare.")
    print("day   normal average   promo average")
    for day in DAYS:
        if day in usable:
            print(f"{day}   {mean(usable[day]['normal']):14.1f}   {mean(usable[day]['promo']):13.1f}")
    groups = [(g["promo"], g["normal"]) for g in usable.values()]
    gap, chance = difference(groups), luck(groups)
    print(f"\nPromotion days: {abs(gap):.1f} {'more' if gap >= 0 else 'fewer'} per day, comparing like with like.")
    print(f"If the promotion did nothing, a gap this big would still appear about {chance:.1%} of the time.")
    if chance < 0.05:
        print("That is hard to explain by luck alone. Now ask whether the gap pays for the discount.")
    else:
        print("Luck could explain that. It does not prove the promotion failed: the test may be too short.")
    if skipped:
        print(f"Left out, because they had only one kind of day: {', '.join(skipped)}")


def positive(text):
    value = float(text)
    if not (math.isfinite(value) and value > 0):
        raise argparse.ArgumentTypeError("use a number above zero")
    return value


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("plan", help="how long to run the test")
    plan.add_argument("--average", type=positive, required=True, help="customers or loads on a typical day")
    plan.add_argument("--spread", type=positive, required=True,
                      help="standard deviation between days of the same weekday")
    plan.add_argument("--lift", type=positive, required=True, help="smallest change worth noticing, in percent")
    checking = commands.add_parser("check", help="compare the results")
    checking.add_argument("csv")
    args = parser.parse_args()
    if args.command == "plan":
        change = args.average * args.lift / 100
        days = days_needed(args.spread, change)
        weeks = math.ceil(2 * days / 7)
        print(f"To notice a change of {change:.1f} a day, plan for {days} promotion days and {days} normal days.")
        print(f"That is about {weeks} weeks if the promotion runs on half of all days.")
        print("A test that long notices a real change of that size about 8 times in 10.")
        if days < 15:
            print("This is a rough formula for short tests, so add a few extra days.")
        return
    try:
        check(args.csv)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
