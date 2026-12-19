"""Measure rebound height from two impacts in a 16-bit PCM WAV recording.

Export a short mono or stereo clip with quiet lead-in and two clear bounces as
signed 16-bit PCM WAV. From this folder run: python3 wav_height.py trial.wav
Try --threshold 0.15 for a quieter second bounce (fraction of peak amplitude).
The default 80 ms quiet gap groups echoes into one impact. Trim other noises.
Field check: film five drops beside a ruler and compare the audio prediction
with the bottom of the ball at its peak. Target mean absolute error under 3 cm.
"""
import argparse
import sys
import wave
from array import array

from bounce_height import rebound_height_cm


def impact_times(path, threshold):
    with wave.open(str(path), "rb") as clip:
        if clip.getsampwidth() != 2 or clip.getcomptype() != "NONE":
            raise ValueError("Export signed 16-bit PCM WAV audio.")
        rate = clip.getframerate()
        channels = clip.getnchannels()
        samples = array("h", clip.readframes(clip.getnframes()))
    if sys.byteorder != "little":
        samples.byteswap()
    peak = max(map(abs, samples), default=0)
    if not peak:
        raise ValueError("Recording is silent or empty.")
    cutoff = threshold * peak
    gap = max(1, round(0.080 * rate))
    last = -gap - 1
    hits = []
    for index, sample in enumerate(samples):
        if abs(sample) < cutoff:
            continue
        frame = index // channels
        if frame - last > gap:
            hits.append(frame / rate)
            if len(hits) == 2:
                return hits
        last = frame
    raise ValueError("Found fewer than two impacts. Check the clip and threshold.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav")
    parser.add_argument("--threshold", type=float, default=0.25)
    args = parser.parse_args()
    if not 0 < args.threshold <= 1:
        parser.error("Choose a threshold above 0 and at most 1.")
    try:
        first, second = impact_times(args.wav, args.threshold)
    except (ValueError, OSError, EOFError, wave.Error) as error:
        parser.exit(1, f"Audio error: {error}\n")
    print(f"Impacts: {first:.3f} s and {second:.3f} s")
    print(f"Estimated rebound height: {rebound_height_cm(first, second):.1f} cm")
