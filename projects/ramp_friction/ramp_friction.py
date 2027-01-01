"""Measure static friction with a cardboard ramp, a small eraser, and a ruler.

Summary: Measures how well an eraser grips a surface by tilting a ramp until it slides.
Needs: Python only, plus cardboard, an eraser and a ruler
Status: The built-in example gives the expected answer. No real ramp measurements recorded yet.

With Python 3 installed, run this file from a terminal. Each pair of numbers
is the vertical rise and horizontal run in cm when the eraser first slides.

    python ramp_friction.py 12 30 13 30 11 30

Quick check: the example prints trial estimates of 0.400, 0.433 and 0.367,
and a median of 0.400. A zero run should produce an input error.

Experiment: place the eraser flat on the board. Slowly lift one end until
the eraser starts sliding on its own. Hold the board still. Measure the
height difference between the board ends and their horizontal separation
along the table. Repeat five times per surface. Try bare cardboard and a
sheet of paper taped flat to the board. Keep the same eraser face down.
Compare the medians and trial ranges to see whether the difference repeats.
"""
import argparse
import math
from statistics import median


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("measurements", nargs="+", type=float,
                        help="alternating rise and horizontal run in cm for each trial")
    args = parser.parse_args()
    values = args.measurements
    if len(values) % 2:
        parser.error("Each trial needs both a rise and a horizontal run.")
    estimates = []
    for rise, run in zip(values[::2], values[1::2]):
        if not (math.isfinite(rise) and math.isfinite(run) and rise >= 0 and run > 0):
            parser.error("Use finite measurements, a nonnegative rise and a positive run.")
        # At first slip, the downhill pull equals the limiting static friction.
        # The resulting coefficient equals tan(angle), or rise / horizontal run.
        coefficient = rise / run
        if not math.isfinite(coefficient):
            parser.error("The rise/run ratio is too large. Check the measurements.")
        estimates.append(coefficient)

    for trial, coefficient in enumerate(estimates, start=1):
        print(f"Trial {trial}: {coefficient:.3f}")
    print(f"Median static friction coefficient: {median(estimates):.3f}")
    print(f"Trial range: {min(estimates):.3f} to {max(estimates):.3f}")


if __name__ == "__main__":
    main()
