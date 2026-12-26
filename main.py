#!/usr/bin/env python3
"""Fastest run-length decoder (Python 3.13, standard library only).

Input: one line of letter/count pairs (a3b2c1) in /input/<id>.in.
Output: the decoded string plus one LF in /output/<id>.out.

Method, chosen by benchmarking (bench.py / bench2.py, NOTES.md):
two C-speed bytes.translate passes turn the line into its letters
(digits blanked) and its counts (letters blanked); split() tokenises
both; a list comprehension repeats each letter its count times and
join() assembles the answer. No re import (loading re costs more
than decoding a small test), no per-character Python loop. The
trailing LF in the input is harmless: it is neither letter nor
digit, so both token streams simply ignore it. Verified byte-exact
on all six kit examples and 300 fuzz cases (NOTES.md).
"""

import os

_DIGITS_TO_SPACE = bytes.maketrans(b"0123456789", b" " * 10)
_LETTERS_TO_SPACE = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz", b" " * 26
)


def decode(data: bytes) -> bytes:
    letters = data.translate(_DIGITS_TO_SPACE).split()
    counts = map(int, data.translate(_LETTERS_TO_SPACE).split())
    return b"".join([letter * count for letter, count in zip(letters, counts)])


def main() -> None:
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name[:-2] + "out", "wb") as f:
        f.write(decode(data) + b"\n")


if __name__ == "__main__":
    main()
