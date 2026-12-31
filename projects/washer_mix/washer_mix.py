"""Washer mix planner for one splittable load.

Summary: Finds the cheapest set of washers for one big load of laundry.
Needs: Python only
Status: The built-in example gives the expected answer. Uses example prices, not checked against posted ones.

Run with Python 3 from this directory:
    python washer_mix.py 55
    python washer_mix.py 55 --available 2 0 1 0 0

Supply available machine counts in 20, 30, 40, 60, 80 lb order.
The second example should pick one 20 lb and one 40 lb washer for $13.25.
With all counts zero it should report insufficient capacity.

Edit MACHINES to match posted prices before use. Weigh dry laundry, separate
incompatible items, and check each machine's loading guidance. This model
assumes the batch can be split freely and all selected machines run once.
"""

import argparse

# (rated capacity in pounds, example cycle price in cents)
MACHINES = [(20, 525), (30, 675), (40, 800), (60, 975), (80, 1075)]


def cheapest_mix(weight, available):
    # For each reachable capacity keep its cheapest mix, preferring fewer cycles.
    plans = {0: (0, 0, ())}
    for (size, price), count in zip(MACHINES, available):
        next_plans = {}
        for capacity, (cost, cycles, mix) in plans.items():
            remaining = max(0, weight - capacity)
            limit = min(count, (remaining + size - 1) // size)
            for used in range(limit + 1):
                total = capacity + used * size
                candidate = (cost + used * price, cycles + used, mix + (used,))
                if total not in next_plans or candidate < next_plans[total]:
                    next_plans[total] = candidate
        plans = next_plans
    return min((plan for capacity, plan in plans.items() if capacity >= weight),
               default=None)


def main():
    parser = argparse.ArgumentParser(description="Find the cheapest available washer mix.")
    parser.add_argument("weight", type=int, help="dry load in whole pounds (round up)")
    parser.add_argument("--available", type=int, nargs=5, default=[1] * 5,
                        help="counts for 20, 30, 40, 60 and 80 lb washers (default one each)")
    args = parser.parse_args()
    if args.weight <= 0 or min(args.available) < 0:
        parser.error("Use a positive weight and nonnegative machine counts.")
    result = cheapest_mix(args.weight, args.available)
    if result is None:
        print("Insufficient available capacity for one round.")
        return
    cost, cycles, mix = result
    for (size, _), count in zip(MACHINES, mix):
        if count:
            print(f"{count} x {size} lb washer")
    print(f"{cycles} cycle(s), total ${cost // 100}.{cost % 100:02d}")


if __name__ == "__main__":
    main()
