"""Estimate rebound height from two consecutive bounce times in a recording.

Summary: Estimates how high a ball bounced from the time between two impacts.
Needs: Python only, plus a sound recording of the bounces
Status: Checked on a made-up recording. No comparison with a ruler recorded yet.
"""
import math


def rebound_height_cm(first, second):
    if not (math.isfinite(first) and math.isfinite(second) and 0 <= first < second):
        raise ValueError("Enter two increasing, nonnegative times in seconds.")
    return 100 * 9.81 * (second - first) ** 2 / 8


if __name__ == "__main__":
    try:
        first = float(input("First impact time in seconds: "))
        second = float(input("Next impact time in seconds: "))
        print(f"Estimated rebound height: {rebound_height_cm(first, second):.1f} cm")
    except ValueError as error:
        print(error)
