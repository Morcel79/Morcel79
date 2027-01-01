import random
import tempfile
import unittest
from pathlib import Path

import quarter_stock as qs


class QuarterStockTest(unittest.TestCase):
    def read(self, rows):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "weekends.csv")
            path.write_text("weekend,quarters_used,ran_out\n" + rows)
            return qs.read_weekends(path)

    def test_resampling_matches_share_of_weekends(self):
        demand = [100, 200, 300, 400]
        results = qs.resample(demand, [50, 200, 400], 5000, random.Random(1))
        for (chance, low, high), expected in zip(results, (1, 0.5, 0)):
            self.assertAlmostEqual(chance, expected, delta=0.02)
            self.assertLessEqual(low, chance)
            self.assertGreaterEqual(high, chance)

    def test_using_exactly_the_stock_is_not_running_out(self):
        self.assertEqual(qs.cautious_chance([100, 200], 200), 1 / 3)

    def test_pick_needs_enough_weekends(self):
        demand = list(range(100, 1000, 100))  # 9 weekends: the lowest is 1 in 10.
        levels = qs.stock_levels(demand, 100)
        self.assertEqual(qs.pick_level(demand, levels, 0.10), 900)
        self.assertEqual(qs.pick_level(demand, levels, 0.20), 800)
        self.assertIsNone(qs.pick_level(demand, levels, 0.05))

    def test_ran_out_weekend_counts_at_every_level(self):
        demand = self.read("a,100,no\nb,150,yes\nc,200,no\n")
        self.assertEqual(demand, [100, qs.UNKNOWN, 200])
        self.assertEqual(qs.cautious_chance(demand, 1000), 2 / 4)

    def test_levels_cover_every_known_weekend(self):
        levels = qs.stock_levels([2450, 3890, qs.UNKNOWN])
        self.assertLessEqual(levels[0], 2450)
        self.assertGreaterEqual(levels[-1], 3890)

    def test_bad_rows_are_refused(self):
        for rows in ("a,100,no\na,200,no\n", "a,-5,no\nb,1,no\n", "a,100,\nb,1,no\n",
                     "a,100\nb,1,no\n", "a,100,no\n"):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.read(rows)


if __name__ == "__main__":
    unittest.main()
