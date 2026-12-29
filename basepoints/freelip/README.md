# Wide FreeLIP sweep for the unexplained base points (28 Dec 2026)

Anthropic's page reproduces six base points (P-192, prime192v2/v3, prime239v1–v3) from FreeLIP's generator
(state ← state·3^121 mod 2^107−1, 26-bit limbs, seeds 20000–20517, seven limbs discarded, ⌈bits/26⌉+1 limbs
per candidate reduced mod p, Euler test) and says the P-224..P-521 and NIST binary base points do not fit. The
page gives no seed range or discard range for what was tried. This folder sweeps the recipe wide.

- `fl.c prime s0 s1`: the six published points (P-192, prime192v2/v3, prime239v1–v3; all six reproduce at seeds 20000, 20512, 20517, 20420, 20507, 20509 with Anthropic's try counts) and P-224/256/384/521; every seed in [s0,s1); every window of L = ⌈bits/26⌉
  and ⌈bits/26⌉+1 limbs at every offset < 760 (so every discard ≤ ~60 and every try count); x = window mod p vs Gx.
  Result: seeds < 2^22 → only the six controls (seed 20000, window ending at limb 24 = discard 7, second try).
- `fl.c bin s0 s1 [--control]`: ten NIST binary curves; targets = Gx, Gy, half-point and (K-curves) quarter-point
  coordinates in polynomial and normal basis (`make_targets.py` → `targets.txt`, 184 values). Candidate readings of each
  window: low m bits, high m bits. Result: seeds < 2^26 → nothing. `--control` plants two windows and both are found.
- `flpoly.c s0 s1 [--control]`: the same windows reduced mod the field polynomial. Result: seeds < 2^18 → nothing.

Not covered: seeds ≥ 2^26 (binary) / 2^22 (prime); other limb widths; NTL's later generators; a draw of y rather than x;
a reduction mod n rather than mod 2^m or f. The negative says the published recipe with small seeds does not produce
these base points under the natural binary-field readings; it does not say what does.

## Clock-seeded extension (29 Dec 2026)
The binary-seed sessions used the Unix clock (halved) as seed, so the FreeLIP sweep was extended from seeds < 2^26 to
clock values: `fl bin 820454400 946684800` (raw seconds, 1 Jan 1996 – 1 Jan 2000) and `fl bin 410227200 473342400`
(halved clocks, same span). Same 184 targets, same windows and readings. hits=0 for both. Prime mode over the same
ranges is ~16 h (a modular reduction per window) and was not run.
