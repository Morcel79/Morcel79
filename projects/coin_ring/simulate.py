"""Make practice coin clips from plate theory, to try coin_ring.py without coins.

Run: python3 simulate.py       (writes practice/train and practice/test)
Then: python3 coin_ring.py score practice/train practice/test

THESE ARE NOT RECORDINGS. A good score here shows that the code runs, not that
real coins can be told apart. Never report it as the experiment's result.

Each coin is treated as a flat disc with free edges. Its ring frequencies are
    f = L / (2 pi a^2) * h * sqrt(E / (12 rho (1 - nu^2)))
with a = radius, h = thickness, E = stiffness, rho = density, nu = Poisson's
ratio, and L about 5.25, 9.07 and 12.2 for the three lowest patterns. The
thickness comes from the coin's mass, because the Mint's figure is for the rim.
"""
import math
import random
import sys
import wave
from array import array
from pathlib import Path

RATE = 44100
PATTERNS = (5.25, 9.07, 12.2)
# Diameter (m) and mass (kg) are US Mint figures. Density (kg/m^3), stiffness (Pa)
# and Poisson's ratio are textbook-style estimates for each metal. The last number,
# how long the ring lasts (s), is a guess: zinc pennies are assumed to fade fastest.
SPECS = {
    "penny": (0.01905, 0.00250, 7150, 100e9, 0.25, 0.015),
    "nickel": (0.02121, 0.00500, 8920, 150e9, 0.33, 0.06),
    "dime": (0.01791, 0.002268, 8920, 120e9, 0.33, 0.08),
    "quarter": (0.02426, 0.00567, 8920, 120e9, 0.33, 0.10),
}


def ring_frequencies(coin):
    diameter, mass, density, stiffness, poisson, _ = SPECS[coin]
    radius = diameter / 2
    thickness = mass / (density * math.pi * radius ** 2)
    speed = math.sqrt(stiffness / (12 * density * (1 - poisson ** 2)))
    return [shape * thickness * speed / (2 * math.pi * radius ** 2)
            for shape in PATTERNS]


def make_drop(coin, rng):
    """Return 1 second of samples: quiet, then a thud, a ring and room noise."""
    start = round(rng.uniform(0.1, 0.3) * RATE)
    last = SPECS[coin][5] * rng.uniform(0.7, 1.3)
    wear = rng.gauss(1, 0.01)  # Assumed 1% spread between coins of one kind.
    tones = [(110 * rng.uniform(0.7, 1.3), rng.uniform(0.5, 1.0), 0.02)]  # Table.
    for freq in ring_frequencies(coin):
        if freq * 1.1 < RATE / 2:
            strength = rng.uniform(0.1, 0.6)
            tones += [(freq * wear, strength, last),
                      (freq * wear * 1.02, strength * rng.random(), last)]
    volume = rng.uniform(4000, 12000)
    samples = array("h")
    for index in range(RATE):
        value = rng.gauss(0, 0.01)
        t = (index - start) / RATE
        if t >= 0:
            value += sum(size * math.exp(-t / fade) * math.sin(2 * math.pi * freq * t)
                         for freq, size, fade in tones)
        samples.append(max(-32768, min(32767, round(volume * value))))
    return samples


def write_wav(path, samples, rate=RATE, channels=1):
    samples = array("h", samples)
    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(str(path), "wb") as clip:
        clip.setnchannels(channels)
        clip.setsampwidth(2)
        clip.setframerate(rate)
        clip.writeframes(samples.tobytes())


def make_set(folder, drops, rng):
    for coin in SPECS:
        place = Path(folder, coin)
        place.mkdir(parents=True, exist_ok=True)
        for number in range(1, drops + 1):
            write_wav(place / f"{number:02}.wav", make_drop(coin, rng))


if __name__ == "__main__":
    for coin in SPECS:
        print(f"{coin:<8}" + "".join(f"{f:8.0f} Hz" for f in ring_frequencies(coin)))
    make_set("practice/train", 6, random.Random(1))
    make_set("practice/test", 4, random.Random(2))
    print("Wrote SIMULATED clips to practice/. They are not real coin data.")
