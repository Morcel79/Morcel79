"""Predict the spin speed at which an off-balance washer starts to slide.

A wet blanket bunched on one side of the drum pulls outward as it spins:
force = mass * radius * (spin rate)^2. The floor holds the washer in place by
friction. This finds the speed where the pull beats the grip.

From this folder run:
    python3 washer_walk.py
    python3 washer_walk.py --unbalanced 2 --grip 0.3
    python3 washer_walk.py --drum vertical
"""
import argparse
import math

G = 9.81


def pull(unbalanced, radius, rpm):
    """Outward force in newtons from the off-balance laundry."""
    return unbalanced * radius * (rpm * 2 * math.pi / 60) ** 2


def limit(total, grip, drum):
    """Smallest spinning force in newtons that makes the washer slide."""
    if drum == "vertical":  # Top loader: the pull is always sideways.
        return grip * total * G
    # Front loader: the pull also lifts the washer for part of each turn, which
    # weakens its grip. The worst angle gives this formula (see README.md).
    return grip * total * G / math.sqrt(1 + grip ** 2)


def sliding_rpm(unbalanced, radius, total, grip, drum="horizontal", passed=1.0):
    """Spin speed where sliding starts. passed is the share reaching the floor."""
    return math.sqrt(limit(total, grip, drum) / (passed * unbalanced * radius)) * 60 / (2 * math.pi)


def positive(text):
    value = float(text)
    if not (math.isfinite(value) and value > 0):
        raise argparse.ArgumentTypeError("use a number above zero")
    return value


def share(text):
    value = positive(text)
    if value > 1:
        raise argparse.ArgumentTypeError("use a number above 0, up to 1")
    return value


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--unbalanced", type=positive, default=1.0, help="off-balance laundry in kg")
    parser.add_argument("--radius", type=positive, default=0.25, help="its distance from the center in meters")
    parser.add_argument("--total", type=positive, default=90.0, help="washer plus wet laundry in kg")
    parser.add_argument("--grip", type=positive, default=0.5, help="static friction coefficient with the floor")
    parser.add_argument("--drum", choices=("horizontal", "vertical"), default="horizontal",
                        help="horizontal for a front loader, vertical for a top loader")
    parser.add_argument("--passed", type=share, default=1.0,
                        help="share of the force that gets past the springs to the floor (1 = no springs)")
    args = parser.parse_args()

    edge = limit(args.total, args.grip, args.drum)
    print(f"The washer slides once the force on the floor passes {edge:.0f} N.\n")
    print("  rpm   force (N)   slides?")
    for rpm in range(200, 1201, 200):
        force = args.passed * pull(args.unbalanced, args.radius, rpm)
        print(f"{rpm:5}   {force:9.0f}   {'yes' if force > edge else 'no'}")
    start = sliding_rpm(args.unbalanced, args.radius, args.total, args.grip, args.drum, args.passed)
    print(f"\nPredicted to start sliding at about {start:.0f} rpm.")
    print("The inputs are examples unless you set them, and this is a simplified model.")


if __name__ == "__main__":
    main()
