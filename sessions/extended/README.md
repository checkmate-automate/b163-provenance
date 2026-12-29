# Extended candidate census (started 28 Dec 2026)

Idea (A. Monks): the four rejected valid candidates are compared against only five accepted curves, so any property will
"separate" them by chance. Continuing each lrand48 stream far past the accepted index yields valid curves the program never
judged — a neutral population that gives base rates.

- `tier1_orderfree.py N`: order-free properties (b, r, c, seed, index) over N candidates per session; prints reject/accept
  values and population frequencies. Run at N = 20,000 (≈10,000 residue candidates per session): every property sits at its
  base rate; nothing separates (results in `tier1_20000.txt`).
- `tier2_enumerate.py <session> N`: the long run (SEA with early abort, ~1–5 s per residue candidate; valid curves ≈ 1 in 900
  candidates). Resumable, appends to `<session>.jsonl`. P-224 and P-256 first; ~45,000 candidates per session for ~50 neutral curves.
- `tier2_analyse.py`: order-dependent properties (n<p, n bit length, t and n modulo small primes, Elkies/Atkin pattern, twist
  and n−1 smoothness, SEA seconds) of rejects and accepts against the population.

Already known from the existing census: eight of the twelve valid-but-unused P-224 candidates have n ≥ 2^224 (negative trace);
a rule "n must fit in L bits" (or n < p) removes exactly those eight and leaves #777, #1485, #5736 and P-256 #876, which have
positive trace like every accepted curve. Among the 17 known valid curves no modular, Elkies/Atkin or size property separates
the four from the five (`tier2_known.txt`).
