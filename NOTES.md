# NOTES — rle-fast-dec24-01

Bounty: Fastest Run-Length Decoder in Python 3.13. Decode one line of
letter/count pairs (≤100,000 pairs, ≤1,000,000 letters out), exact
bytes plus one LF; passing entries ranked by least CPU time net of a
null-entry control. Deadline 2026-12-26T15:00Z.

## Method search (bench.py, bench2.py)

Five methods benchmarked on the kit practice files and synthetic
shapes (100k pairs count≤9, 50k pairs count≤20, 1k pairs count≤1000,
100 pairs count≤10000, 3 pairs), correctness asserted against a plain
reference and the kit reference outputs:

- regex findall: import cost alone (~0.036s on a 3-pair test per the
  kit rules) swamps small tests; also slowest on large ones.
- per-character Python loop: 1.7–2.6× slower than the winner.
- letters-by-deletion + bytes([l]) per pair: slow (allocates per pair).
- translate+split, generator join: close second.
- translate+split, list comprehension with map(int, ...): winner.
  Interleaved timing on this VM: p1-practice ~39ms/run,
  p2-large ~56ms/run (decode only; grader CPU differs, ranking is
  relative). map(bytes.__mul__) and operator.mul variants were tried
  and were not faster than the list comprehension.

Two C-speed translate passes (digits→space, letters→space) plus
split() tokenise without any Python-level scanning; the only Python
loop is the repeat-and-join comprehension. Only `os` is imported.

## Verification

- All six kit examples byte-exact, including ex3-one-pair
  (k1000000 → 1,000,001 bytes) and p2-large (200,792 → 1,000,001).
- 300 fuzz cases vs a pair-list reference, adjacent same letters
  (a2a3), single pair at the 1,000,000 cap.
- Repo well under the 1 MiB cap; no lookup tables.
