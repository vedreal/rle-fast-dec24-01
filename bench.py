#!/usr/bin/env python3
"""Benchmark RLE decode methods (local only, not shipped in repo files list
unless noted). Correctness checked against a plain reference."""
import glob, random, time

KIT = glob.glob("/home/hatch/workspace/makefun/waveC-dec24-kits/"
                "u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/kit/*-kit")[0]

def ref(data):
    out = bytearray(); i = 0; n = len(data)
    while i < n:
        c = data[i]; i += 1; v = 0
        while i < n and 48 <= data[i] <= 57:
            v = v * 10 + data[i] - 48; i += 1
        out += bytes([c]) * v
    return bytes(out)

DIG2SP = bytes.maketrans(b"0123456789", b"          ")
LET2SP = bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz", b" " * 26)

def m_translate_split(data):
    letters = data.translate(DIG2SP).split()
    counts = data.translate(LET2SP).split()
    return b"".join(l * int(c) for l, c in zip(letters, counts))

def m_translate_map(data):
    letters = data.translate(DIG2SP).split()
    counts = map(int, data.translate(LET2SP).split())
    return b"".join([l * c for l, c in zip(letters, counts)])

# letters are every token start; counts via split on letters only, first empty
def m_split_counts(data):
    parts = data.translate(LET2SP).split()
    letters = data.translate(DIG2SP).split()
    return b"".join(l * int(c) for l, c in zip(letters, parts))

def m_loop(data):
    out = []; i = 0; n = len(data)
    while i < n:
        c = data[i:i+1]; i += 1; v = 0
        while i < n and 48 <= data[i] <= 57:
            v = v * 10 + data[i] - 48; i += 1
        out.append(c * v)
    return b"".join(out)

def m_regex(data):
    import re
    return b"".join(l * int(c) for l, c in re.findall(rb"([a-z])(\d+)", data))

# Expand via translate table for single-digit counts fast path is complex;
# try: replace each pair using bytes translation on digits with markers.
def m_letters_bytes(data):
    # letters in order = data with digits deleted
    letters = data.translate(None, b"0123456789")
    counts = data.translate(LET2SP).split()
    return b"".join(bytes([l]) * int(c) for l, c in zip(letters, counts))

METHODS = [m_translate_split, m_translate_map, m_loop, m_regex, m_letters_bytes]

def bench(name, data):
    data = data.strip()
    want = ref(data)
    print(f"\n{name}: in={len(data)} out={len(want)}")
    for m in METHODS:
        got = m(data)
        assert got == want, (m.__name__, name)
        reps = 200 if len(data) < 5000 else 30
        best = 1e9
        for _ in range(5):
            t = time.perf_counter()
            for _ in range(reps):
                m(data)
            best = min(best, (time.perf_counter() - t) / reps)
        print(f"  {m.__name__:20s} {best*1000:8.3f} ms")

for name in ["ex4-edges", "p1-practice", "p2-large"]:
    bench(name, open(f"{KIT}/examples/input/{name}.in", "rb").read())

rng = random.Random(42)
def synth(pairs, maxcount):
    parts = []
    for _ in range(pairs):
        parts.append(bytes([rng.randint(97, 122)]) +
                     str(rng.randint(1, maxcount)).encode())
    return b"".join(parts)

bench("synth 100k pairs count<=9 (out>1M cap ignored)", synth(100000, 9))
bench("synth 50k pairs count<=20", synth(50000, 20))
bench("synth 1000 pairs count<=1000", synth(1000, 1000))
bench("synth 100 pairs count<=10000", synth(100, 10000))
bench("synth 3 pairs", b"a3b2c1")
print("\nall correct")
