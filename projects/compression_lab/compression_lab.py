"""Run-length compression lab for students. Requires Python 3 and no packages.

Summary: Shows how the order of data changes how small it can be compressed.
Needs: Python only
Status: Tested. Every run unpacks its results and checks them against the original.

From this folder, run: python3 compression_lab.py
Each row uses 256 A bytes and 256 B bytes. Predict which order packs smallest.
Try another run length: python3 compression_lab.py --block 16
The default block length of 8 should pack the block pattern into 128 bytes.
A packed pair stores a one-byte count followed by one byte of data.
The percentage is packed size divided by original size; above 100% is expansion.
Every row is decoded and checked against its input. No physical tests are needed.
"""

import argparse
from itertools import groupby
from random import Random


def encode(data):
    packed = bytearray()
    for value, group in groupby(data):
        count = sum(1 for _ in group)
        while count:
            chunk = min(count, 255)
            packed.extend((chunk, value))
            count -= chunk
    return bytes(packed)


def decode(packed):
    if len(packed) % 2:
        raise ValueError("Incomplete count/value pair")
    output = bytearray()
    for index in range(0, len(packed), 2):
        count, value = packed[index:index + 2]
        if count == 0:
            raise ValueError("Run length must be positive")
        output.extend(bytes([value]) * count)
    return bytes(output)


def main():
    parser = argparse.ArgumentParser(description="Measure how byte order affects compression.")
    parser.add_argument("--block", type=int, default=8, help="bytes per block (1 to 256)")
    args = parser.parse_args()
    if not 1 <= args.block <= 256:
        parser.error("--block must be between 1 and 256")

    grouped = b"A" * 256 + b"B" * 256
    shuffled = bytearray(grouped)
    Random(42).shuffle(shuffled)
    blocks = bytearray()
    for start in range(0, 256, args.block):
        width = min(args.block, 256 - start)
        blocks.extend(b"A" * width + b"B" * width)

    print("Order         Original   Packed   % of original")
    for label, data in [("grouped", grouped), ("alternating", b"AB" * 256),
                        ("blocks", blocks), ("shuffled", shuffled)]:
        packed = encode(data)
        if decode(packed) != data:
            raise RuntimeError(f"Round trip failed for {label}")
        print(f"{label:<12} {len(data):8} {len(packed):8} {100 * len(packed) / len(data):14.1f}")


if __name__ == "__main__":
    main()
