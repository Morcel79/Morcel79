# Which coin was that?

- Summary: Guesses whether a dropped coin was a penny, nickel, dime or quarter from its ring.
- Needs: Python only, plus a microphone and coins
- Status: Tested on simulated sound only. Not yet tried on real coins, so there is no accuracy result.

Drop a coin on a hard table, record the ring, and let Python guess whether it
was a penny, nickel, dime or quarter.

The simulated score is not a finding.

## Try it without coins

Run these from this folder. Nothing needs installing beyond Python 3.

    python3 simulate.py
    python3 coin_ring.py score practice/train practice/test

## Record the real drops

1. Pick **one coin of each kind**. Use a penny dated 1983 or later (older ones can
   be mostly copper) and a dime and quarter dated 1965 or later (older ones are
   silver). Write down the dates.
2. Use a hard table in a quiet room. Mark the drop spot and the microphone spot,
   about 20 cm apart, and don't move them.
3. Drop from 10 cm. Record one drop per clip: a short quiet lead-in, the drop, then
   at least one second more. Don't let a hand or another coin touch it while it rings.
4. Do **10 drops of each coin for training**. Switch coins between drops (penny,
   nickel, dime, quarter, repeat) so a change in the room can't pass for a coin.
5. On **another day**, do **10 more drops of each for testing**, set up the same way.
6. Save uncompressed audio at 44,100 Hz or higher. Compressed recordings can lose
   the high frequencies this needs. Export as signed 16-bit PCM WAV.

Sort the 80 clips like this. Git ignores the folder, so keep your own backup.

    recordings/train/penny/01.wav     recordings/test/penny/01.wav
    recordings/train/nickel/01.wav    recordings/test/nickel/01.wav
    ... and the same for dime and quarter

## Look first, then score

    python3 coin_ring.py peaks recordings/train/quarter/*.wav

Do the strongest frequencies repeat from drop to drop, and differ between coins?
If not, fix the recording before going on. Then:

    python3 coin_ring.py score recordings/train recordings/test
    python3 coin_ring.py guess recordings/train mystery.wav

Decide on any changes using the training clips only. If you adjust the program after
seeing the test score, record new test clips.

## How it works

It finds the impact, skips the 5 ms click, and measures how loud the next 0.19 s
(at 44.1 kHz) is in 250 Hz steps from 5 to 20 kHz. Each coin's training clips are
averaged, and a new clip gets the name of the closest average.

A flat-disc formula, with estimated metal properties, predicts these rings:

| Coin | Lowest | Next |
|---|---|---|
| Quarter | 8.8 kHz | 15.1 kHz |
| Dime | 11.8 kHz | 20.4 kHz |
| Penny (zinc) | 12.6 kHz | 21.8 kHz |
| Nickel | 14.8 kHz | 25.5 kHz |

One published measurement of a 2016 quarter found 8.7, 9.3 and 15.4 kHz, close to
the prediction. The other three coins are unchecked. Dime and penny are predicted to
be close together, and a nickel is close to the quarter's second ring, so watch for
those mix-ups.

## Limits

- It always picks one of the four coins, even for a clap or a foreign coin.
- With one coin of each kind, a good score shows it can recognize *those four coins*.
  To claim it works on any quarter, test with quarters it was not trained on.
- 40 test drops is a small sample. 36 of 40 correct is 90%, but the 95% interval
  runs from about 77% to 96%, and it assumes the drops are independent.

## Sources

- Coin sizes and masses: [US Mint](https://www.usmint.gov/learn/coin-and-medal-programs/coin-specifications)
- Quarter frequencies: [Can one hear the fate of a coin?](https://cs.stanford.edu/%7Ekach/can-one-hear-the-fate-of-a-coin.pdf)

Tests: `python3 -m unittest`
