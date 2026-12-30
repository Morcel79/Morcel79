"""Guess a coin (penny, nickel, dime, quarter) from the ring of one drop.

Record one drop per 16-bit PCM WAV clip and sort the clips into folders:
    recordings/train/penny/01.wav ...   recordings/test/penny/01.wav ...

From this folder run:
    python3 coin_ring.py peaks recordings/train/penny/01.wav
    python3 coin_ring.py score recordings/train recordings/test
    python3 coin_ring.py guess recordings/train mystery.wav

No recordings yet? Run python3 simulate.py for made-up practice clips.
See README.md for how to record. Needs only the Python standard library.
"""
import argparse
import cmath
import math
import sys
import wave
from array import array
from pathlib import Path

COINS = ("penny", "nickel", "dime", "quarter")
LOW_HZ, HIGH_HZ = 5000, 20000  # Table thuds sit below this; coin rings are inside.
BIN_HZ = 250
SKIP_S = 0.005  # Skip the click of the impact itself.
WINDOW = 8192  # Samples analyzed: about 0.19 s at 44.1 kHz.


def read_wav(path):
    """Return (sample rate, mono samples) from a 16-bit PCM WAV file."""
    with wave.open(str(path), "rb") as clip:
        if clip.getsampwidth() != 2 or clip.getcomptype() != "NONE":
            raise ValueError("Export signed 16-bit PCM WAV audio.")
        rate = clip.getframerate()
        channels = clip.getnchannels()
        samples = array("h", clip.readframes(clip.getnframes()))
    if rate < 44100:
        raise ValueError(f"Recorded at {rate} Hz; use 44100 Hz or higher.")
    if sys.byteorder != "little":
        samples.byteswap()
    # Keep one channel: adding two microphones can cancel high frequencies.
    return rate, samples[::channels]


def fft(values):
    """Recursive FFT. The length must be a power of two."""
    size = len(values)
    if size == 1:
        return list(values)
    even, odd = fft(values[::2]), fft(values[1::2])
    turned = [cmath.exp(-2j * math.pi * k / size) * odd[k] for k in range(size // 2)]
    return [e + t for e, t in zip(even, turned)] + [e - t for e, t in zip(even, turned)]


def ring_spectrum(path):
    """Return [(frequency, power), ...] for the ring just after the first impact."""
    rate, samples = read_wav(path)
    peak = max(map(abs, samples), default=0)
    if not peak:
        raise ValueError("Recording is silent or empty.")
    # Same rule as bounce_height/wav_height.py: first sample over 25% of the peak.
    hit = next(i for i, sample in enumerate(samples) if abs(sample) >= 0.25 * peak)
    start = hit + round(SKIP_S * rate)
    ring = samples[start:start + WINDOW]
    if len(ring) < WINDOW:
        raise ValueError("Clip ends too soon. Leave a second after the drop.")
    # A Hann window fades both ends so the cut edges don't add false frequencies.
    faded = [s * (0.5 - 0.5 * math.cos(2 * math.pi * i / WINDOW))
             for i, s in enumerate(ring)]
    result = fft(faded)
    return [(k * rate / WINDOW, abs(result[k]) ** 2) for k in range(WINDOW // 2)]


def strongest_peaks(spectrum, count=5, apart_hz=200):
    """Return the strongest separate peaks as (frequency, share of the strongest)."""
    band = [point for point in spectrum if LOW_HZ <= point[0] < HIGH_HZ]
    chosen = []
    for freq, power in sorted(band, key=lambda point: -point[1]):
        if power and all(abs(freq - other) >= apart_hz for other, _ in chosen):
            chosen.append((freq, power))
            if len(chosen) == count:
                break
    return [(freq, power / chosen[0][1]) for freq, power in chosen]


def fingerprint(path):
    """Describe a ring as loudness per 250 Hz bin, scaled to ignore volume."""
    bins = [0.0] * ((HIGH_HZ - LOW_HZ) // BIN_HZ)
    for freq, power in ring_spectrum(path):
        if LOW_HZ <= freq < HIGH_HZ:
            bins[int((freq - LOW_HZ) // BIN_HZ)] += power
    loud = [math.sqrt(power) for power in bins]
    # Share a little with neighboring bins, since no two coins match exactly.
    padded = [0.0] + loud + [0.0]
    smooth = [padded[i - 1] / 2 + padded[i] + padded[i + 1] / 2
              for i in range(1, len(padded) - 1)]
    return unit(smooth)


def unit(values):
    length = math.sqrt(sum(v * v for v in values))
    if not length:
        raise ValueError("No sound between 5 and 20 kHz.")
    return [v / length for v in values]


def clips(folder):
    """Return {coin: [paths]} from folder/penny, folder/nickel and so on."""
    found = {}
    for coin in COINS:
        found[coin] = sorted(p for p in Path(folder, coin).glob("*")
                             if p.suffix.lower() == ".wav")
        if not found[coin]:
            raise ValueError(f"No WAV files in {Path(folder, coin)}")
    return found


def try_fingerprint(path):
    try:
        return fingerprint(path)
    except (ValueError, OSError, EOFError, wave.Error) as error:
        raise ValueError(f"{path}: {error}") from error


def train(folder):
    """Average the fingerprints of each coin's training clips."""
    return {coin: unit([sum(column) for column in zip(*map(try_fingerprint, paths))])
            for coin, paths in clips(folder).items()}


def rank(model, print_):
    """Return [(similarity, coin), ...], best match first. 1.0 is identical."""
    return sorted(((sum(a * b for a, b in zip(average, print_)), coin)
                   for coin, average in model.items()), reverse=True)


def check_unseen(train_folder, test_folder):
    """Refuse a test clip that is a copy of a training clip."""
    seen = {p.read_bytes(): p for paths in clips(train_folder).values() for p in paths}
    for paths in clips(test_folder).values():
        for path in paths:
            if path.read_bytes() in seen:
                raise ValueError(f"{path} is a copy of {seen[path.read_bytes()]}. "
                                 "Test only on clips the program has not seen.")


def score(train_folder, test_folder):
    """Return {actual coin: {guessed coin: count}} for the test clips."""
    check_unseen(train_folder, test_folder)
    model = train(train_folder)
    table = {coin: dict.fromkeys(COINS, 0) for coin in COINS}
    for coin, paths in clips(test_folder).items():
        for path in paths:
            table[coin][rank(model, try_fingerprint(path))[0][1]] += 1
    return table


def print_score(table):
    print("actual    " + "".join(f"{'-> ' + coin:>11}" for coin in COINS))
    for coin in COINS:
        print(f"{coin:<10}" + "".join(f"{table[coin][guess]:>11}" for guess in COINS))
    right = sum(table[coin][coin] for coin in COINS)
    total = sum(sum(row.values()) for row in table.values())
    biggest = max(sum(row.values()) for row in table.values())
    print(f"\nCorrect: {right} of {total} ({right / total:.0%})")
    print(f"Always guessing one coin would get at most {biggest / total:.0%}.")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("peaks", help="list a clip's strongest frequencies") \
        .add_argument("wav", nargs="+")
    scoring = commands.add_parser("score", help="test on clips it has not seen")
    scoring.add_argument("train")
    scoring.add_argument("test")
    guessing = commands.add_parser("guess", help="guess the coin in one clip")
    guessing.add_argument("train")
    guessing.add_argument("wav")
    args = parser.parse_args()
    try:
        if args.command == "peaks":
            for path in args.wav:
                print(path)
                for freq, share in strongest_peaks(ring_spectrum(path)):
                    print(f"  {freq:7.0f} Hz  {'#' * max(1, round(30 * share))}")
        elif args.command == "score":
            print_score(score(args.train, args.test))
        else:
            ranking = rank(train(args.train), try_fingerprint(args.wav))
            print(f"Best guess: {ranking[0][1]}")
            for similarity, coin in ranking:
                print(f"  {coin:<8} similarity {similarity:.2f}")
            print("It always picks one of the four, even for a different sound.")
    except (ValueError, OSError, EOFError, wave.Error) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
