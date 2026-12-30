"""Run: python3 -m unittest    (simulated sound only, no real coins)"""
import math
import random
import shutil
import tempfile
import unittest
from pathlib import Path

import coin_ring
import simulate


def tone(freq, rate=44100, seconds=1.0, start=0.2):
    return [0 if i < start * rate else
            round(9000 * math.sin(2 * math.pi * freq * i / rate))
            for i in range(round(seconds * rate))]


class CoinRingTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        self.clip = self.dir / "clip.wav"

    def test_finds_a_known_frequency_at_common_rates(self):
        for rate in (44100, 48000):
            simulate.write_wav(self.clip, tone(8700, rate), rate)
            top = coin_ring.strongest_peaks(coin_ring.ring_spectrum(self.clip))[0][0]
            self.assertAlmostEqual(top, 8700, delta=6)

    def test_stereo_uses_one_channel_and_correct_pitch(self):
        # Opposite channels would cancel to silence if they were added.
        stereo = [value for s in tone(12000) for value in (s, -s)]
        simulate.write_wav(self.clip, stereo, channels=2)
        top = coin_ring.strongest_peaks(coin_ring.ring_spectrum(self.clip))[0][0]
        self.assertAlmostEqual(top, 12000, delta=6)

    def test_volume_does_not_change_the_fingerprint(self):
        simulate.write_wav(self.clip, tone(9000))
        loud = coin_ring.fingerprint(self.clip)
        simulate.write_wav(self.clip, [round(s / 4) for s in tone(9000)])
        for a, b in zip(loud, coin_ring.fingerprint(self.clip)):
            self.assertAlmostEqual(a, b, places=2)

    def test_bad_clips_are_refused(self):
        for samples, rate, words in (([0] * 44100, 44100, "silent"),
                                     (tone(3000, 16000), 16000, "44100"),
                                     (tone(9000, seconds=0.25), 44100, "too soon")):
            simulate.write_wav(self.clip, samples, rate)
            with self.assertRaisesRegex(ValueError, words):
                coin_ring.fingerprint(self.clip)

    def test_theory_is_near_the_published_quarter(self):
        # 8.7, 9.3 and 15.4 kHz were measured for a 2016 quarter (see README).
        low, middle, _ = simulate.ring_frequencies("quarter")
        self.assertAlmostEqual(low, 9000, delta=450)
        self.assertAlmostEqual(middle, 15400, delta=770)

    def test_scores_simulated_drops_and_refuses_copies(self):
        simulate.make_set(self.dir / "train", 4, random.Random(10))
        simulate.make_set(self.dir / "test", 3, random.Random(11))
        table = coin_ring.score(self.dir / "train", self.dir / "test")
        self.assertEqual(sum(sum(row.values()) for row in table.values()), 12)
        self.assertGreaterEqual(sum(table[c][c] for c in coin_ring.COINS), 10)
        shutil.copy(self.dir / "train/dime/01.wav", self.dir / "test/dime/99.wav")
        with self.assertRaisesRegex(ValueError, "copy"):
            coin_ring.score(self.dir / "train", self.dir / "test")


if __name__ == "__main__":
    unittest.main()
