import contextlib
import io
import itertools
import random
import tempfile
import unittest
from pathlib import Path

from promo_test import check, days_needed, difference, luck, read_days


def write(folder, text):
    path = Path(folder, "days.csv")
    path.write_text(text, encoding="utf-8")
    return path


class PromoTest(unittest.TestCase):
    def test_textbook_sample_size(self):
        # Half a standard deviation, 80% power, 5% two-sided: 63 per group.
        self.assertEqual(days_needed(20, 10), 63)
        self.assertEqual(days_needed(20, 5), 252)  # Half the change needs four times the days.

    def test_planned_length_finds_a_real_change_8_times_in_10(self):
        rng = random.Random(7)
        found = 0
        for trial in range(200):
            promo = [rng.gauss(115, 15) for _ in range(days_needed(15, 15))]
            normal = [rng.gauss(100, 15) for _ in range(days_needed(15, 15))]
            found += luck([(promo, normal)], shuffles=400, seed=trial) < 0.05
        self.assertTrue(0.70 <= found / 200 <= 0.90, found / 200)

    def test_false_alarms_are_rare(self):
        rng = random.Random(8)
        alarms = 0
        for trial in range(300):
            groups = [([rng.gauss(base, 10) for _ in range(4)], [rng.gauss(base, 10) for _ in range(4)])
                      for base in (50, 200)]
            alarms += luck(groups, shuffles=400, seed=trial) < 0.05
        self.assertLess(alarms / 300, 0.09)

    def test_luck_matches_counting_every_arrangement(self):
        promo, normal = [12, 15, 14], [10, 11, 13]
        everyone, real, hits, total = promo + normal, abs(difference([(promo, normal)])), 0, 0
        for chosen in itertools.combinations(range(6), 3):
            a = [everyone[i] for i in chosen]
            b = [everyone[i] for i in range(6) if i not in chosen]
            hits += abs(difference([(a, b)])) >= real - 1e-9
            total += 1
        self.assertAlmostEqual(luck([(promo, normal)], 20000), hits / total, delta=0.015)

    def test_busy_weekday_does_not_fake_a_result(self):
        # Promo mostly on Saturdays: the plain averages differ, the fair comparison does not.
        groups = [([200, 200, 200], [200]), ([50], [50, 50, 50])]
        self.assertEqual(difference(groups), 0)

    def test_files(self):
        with tempfile.TemporaryDirectory() as folder:
            table = read_days(write(folder, "weekday,promo,count\nSaturday,Yes,9\nsat,no,7\n"))
            self.assertEqual(table, {"Sat": {"promo": [9.0], "normal": [7.0]}})
            for bad in ("day,count\nMon,3\n", "weekday,promo,count\nMon,maybe,3\n",
                        "weekday,promo,count\nMon,yes,-1\n", "weekday,promo,count\nMon,yes\n"):
                with self.assertRaises(ValueError):
                    read_days(write(folder, bad))
            with self.assertRaises(ValueError):
                check(write(folder, "weekday,promo,count\nMon,yes,3\nTue,no,3\n"))

    def test_sample_file_runs(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            check(Path(__file__).with_name("sample_days.csv"))
        self.assertIn("comparing like with like", out.getvalue())


if __name__ == "__main__":
    unittest.main()
