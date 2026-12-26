#!/usr/bin/env python3
"""Interleaved timing of RLE variants to cut VM noise."""
import glob, time
KIT = glob.glob("/home/hatch/workspace/makefun/waveC-dec24-kits/"
  "u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/kit/*-kit")[0]
DIG2SP = bytes.maketrans(b"0123456789", b" " * 10)
LET2SP = bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz", b" " * 26)

def v_split_map(data):
    letters = data.translate(DIG2SP).split()
    counts = map(int, data.translate(LET2SP).split())
    return b"".join([l * c for l, c in zip(letters, counts)])

def v_del_map(data):
    letters = data.translate(None, b"0123456789")
    counts = map(int, data.translate(LET2SP).split())
    return b"".join([bytes([l]) * c for l, c in zip(letters, counts)])

def v_split_gen(data):
    letters = data.translate(DIG2SP).split()
    counts = data.translate(LET2SP).split()
    return b"".join(l * int(c) for l, c in zip(letters, counts))

# Pre-expanded single letters table indexed by byte value.
EXPAND = [bytes([i]) for i in range(256)]
def v_del_table(data):
    letters = data.translate(None, b"0123456789")
    counts = map(int, data.translate(LET2SP).split())
    return b"".join([EXPAND[l] * c for l, c in zip(letters, counts)])

def v_mul_map(data):
    from operator import mul
    letters = data.translate(DIG2SP).split()
    counts = map(int, data.translate(LET2SP).split())
    return b"".join(map(mul, letters, counts))

VARIANTS = [v_split_map, v_del_map, v_split_gen, v_del_table, v_mul_map]
for name in ["p1-practice", "p2-large"]:
    data = open(f"{KIT}/examples/input/{name}.in", "rb").read().strip()
    want = open(f"{KIT}/examples/reference/{name}.out", "rb").read().strip()
    for v in VARIANTS:
        assert v(data) == want, (v.__name__, name)
    totals = {v.__name__: 0.0 for v in VARIANTS}
    reps = 15
    for _ in range(reps):
        for v in VARIANTS:
            t = time.perf_counter(); v(data); totals[v.__name__] += time.perf_counter() - t
    print(name, {k: round(v / reps * 1000, 2) for k, v in totals.items()}, "ms/run")
print("all correct")
