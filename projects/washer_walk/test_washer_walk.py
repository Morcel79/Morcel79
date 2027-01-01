import math
import subprocess
import sys
import unittest
from pathlib import Path

from washer_walk import G, limit, pull, sliding_rpm


def slides_at_some_angle(force, total, grip, steps=36000):
    """Check every angle of one turn directly, without the formula."""
    for step in range(steps):
        angle = 2 * math.pi * step / steps
        sideways = abs(force * math.cos(angle))
        floor_push = total * G - force * math.sin(angle)
        if sideways > grip * floor_push:
            return True
    return False


class WasherWalk(unittest.TestCase):
    def test_pull_by_hand(self):
        # 60 rpm is 2*pi radians a second, so 1 kg at 1 m needs (2*pi)^2 N.
        self.assertAlmostEqual(pull(1, 1, 60), 4 * math.pi ** 2)

    def test_double_speed_is_four_times_the_pull(self):
        self.assertAlmostEqual(pull(2, 0.3, 800), 4 * pull(2, 0.3, 400))

    def test_front_loader_formula_matches_checking_every_angle(self):
        for grip in (0.1, 0.3, 0.5, 0.9, 1.5):
            edge = limit(90, grip, "horizontal")
            self.assertFalse(slides_at_some_angle(edge * 0.999, 90, grip), grip)
            self.assertTrue(slides_at_some_angle(edge * 1.001, 90, grip), grip)

    def test_sliding_speed_is_where_the_forces_meet(self):
        for drum in ("horizontal", "vertical"):
            rpm = sliding_rpm(1.5, 0.25, 90, 0.4, drum, passed=0.2)
            self.assertAlmostEqual(0.2 * pull(1.5, 0.25, rpm), limit(90, 0.4, drum))

    def test_directions_make_sense(self):
        base = sliding_rpm(1, 0.25, 90, 0.5)
        self.assertLess(sliding_rpm(2, 0.25, 90, 0.5), base)
        self.assertGreater(sliding_rpm(1, 0.25, 120, 0.5), base)
        self.assertGreater(sliding_rpm(1, 0.25, 90, 0.8), base)
        self.assertGreater(sliding_rpm(1, 0.25, 90, 0.5, "vertical"), base)
        self.assertAlmostEqual(sliding_rpm(1, 0.25, 90, 0.5, passed=0.25), 2 * base)

    def test_command_line(self):
        script = Path(__file__).with_name("washer_walk.py")
        run = lambda *args: subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True)
        self.assertIn("Predicted to start sliding", run().stdout)
        for bad in (["--grip", "0"], ["--unbalanced", "nan"], ["--passed", "1.5"]):
            self.assertEqual(run(*bad).returncode, 2, bad)


if __name__ == "__main__":
    unittest.main()
