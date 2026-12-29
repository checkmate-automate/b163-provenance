# Interleaving (stride) sweep

Lesson from the KEA test vector (seed repo, `kea/`): a program that generates several quantities at once deals one
generator stream among them, so a value's words are every k-th output, not consecutive ones. Sweeps that model a
target as consecutive outputs miss that case.

- `stride_sweep.py` — LCG family (drand48/Java, ANSI C mod 2^32 and 2^31, MSVC, Borland, VAX 69069, NR ranqd1, Knuth
  MMIX, Cray RANF): every k-th output is an LCG with (A^k, C(1+A+...+A^(k-1))); truncated-LCG lattice at strides 1-32
  over 8/16/32-bit packings and all output windows, forward/byte-reversed/bit-reversed, targets B-163, FIPS 186 App 5
  SEED and XKEY. Planted controls (drand48 top bytes stride 5; VAX words stride 3) found. Target hits: none.
  Run from the repo root: `python3 generators/stride/stride_sweep.py` (needs fpylll, numpy). ~30 s.
- `mt_stride.c` — MT19937 (1998 init 69069 and 2002 init_genrand) and glibc random() TYPE_3, seeds every second
  1995-01-01..2000-01-01 and 0..2^20, first 40 outputs searched for the five words at strides 1-8, both word orders,
  both byte orders. `./mt_stride ctl` plants a control (found); `./mt_stride` ~18 min: hits=0.
- `fresh.c` — "fresh process" model from the KEA result (the seed was the library default): B-163/SEED/XKEY as outputs of
  DEFAULT-seeded rand() (1), BSD/glibc random() (srandom(1)) and the drand48 family (0x1234ABCD330E), any position in the
  first 2^22 outputs, strides 1-64, 32-bit/31-bit word and five byte packings, both orders. `./fresh ctl` plants two
  controls (found); `./fresh`: hits=0 (2 s).
- `unknown_lcg.py` — unknown-constant fit: are the five words consecutive FULL-STATE outputs of ANY affine generator
  x <- a x + c, mod 2^32 / 2^31 (low and top 31 bits) / 2^30, or mod 2^31-1 / 2^32-5 (affine and multiplicative)?
  Solved 2-adically from the words themselves, so every stride is covered at once. Control (random a, c mod 2^32)
  recovered; B-163, SEED, XKEY: no (a, c) fits in any order or byte order. Closes all full-state LCGs at all strides.
- mrand48/jrand48 (and drand48*2^32) seed-free at strides 1-64, both word and byte orders: none (run inline, see ledger).

## The sign-alternation lead (B-163, FIPS 186 App 5 SEED and XKEY all read −+−+− as signed 32-bit words)

- `mask31.py` — bit 31 masked (and top-31, complement, negation readings): the five 31-bit remainders as consecutive
  lrand48 (seed-free, 2^17 brute), BSD rand()/glibc TYPE_0, RANDU, Park–Miller outputs at strides 1–64, both orders.
  Control (lrand48 stride 5 with bit 31 set on alternate words) found. No hit.
- `pairdiff.py` — same-offset-two-streams model: per-word differences of each pair as a truncated multiplicative
  sequence delta·a^(ik) (carry ±1) for drand48 (32- and 31-bit outputs), BSD rand, VAX, ANSI 2^32, MSVC, NR ranqd1,
  strides 1–64. Control found. No hit.
- `human.py` — human-randomness features (adjacent repeats, nibble high/low alternation, letter count, distinct
  nibbles, byte-level alternation) against 14 lrand48-made seeds and 100,000 uniform values: all three unexplained values
  are at expectation at nibble and byte level; the only anomaly is the 32-bit sign alternation (P = 2^-15 for three
  independent uniform values to share −+−+−; P-521, a known lrand48 seed, also alternates — base rate 1/16 per value).
- Inline: word-level recurrences that would force alternation (w' = c − w, w' = w + c, w' = w ⊕ c, lag-2 ±1 forms,
  alternate-word negation followed by an affine fit mod 2^32 incl. the 2-adic cases): none fits any of the three.
Audit (29 Dec 2026): SEED and XKEY come from one 1994 document and almost certainly one tool run, so they are one
sample, not two; the honest coincidence is "the 1994 tool and the 1999 tool both alternate", P ≈ 2^-5 for any shared
5-word top-bit pattern between two independent values — unremarkable. Further negatives: SEED/XKEY (and B-163) dealt
round-robin from one stream (all interleavings, both orders; full-32/low-31 unknown-constant fits, lrand48, mrand48):
none; |signed| magnitude reading (negative words stored as magnitudes) as 31-bit LCG / lrand48 at strides 1–32: none;
16-bit halves show no sign pattern.
Status: demoted to a recorded observation. Not a lead.

## Solver-audit batch (29 Dec 2026, `solver_audit.py`, ~10 s, no hits)
Bit-level packings the word/byte lattices cannot see: (1) two consecutive raw 48-bit drand48 states anywhere in the
160 bits (any bit offset, both bit orders); (2) contiguous 31-bit outputs of lrand48 / BSD rand / RANDU at bit offsets
0–30; (3) contiguous 15-bit outputs of SVR4-style and MSVC rand() by lattice at offsets 0–14; (4) per-word byte-swapped
words with bit 31 masked as lrand48 at strides 1–16; (5) SHA-1/MD5/double-SHA-1 of 40 curve-name strings × 8 formats.

## Half clocks and rejection draws (29 Dec 2026)
Anthropic's binary-curve sessions used a halved clock; the seeded sweeps above used raw seconds only. Reruns:
- `mt_stride_half.c` — MT19937 ×2 and glibc/BSD random(), seeds = half-clocks for 1990–2000 (315,532,800–473,342,400),
  first 40 outputs, strides 1–8, both orders: hits=0 (~18 min).
- `qtime_half.c` — KEA q as five rand() outputs after srand(t/2), 1993–mid-1998: no hit.
- `session200.c` — rejection-draw model: raw AND half clocks 1997–2000; MT19937 (2002 and 1998 inits) as five consecutive
  32-bit words anywhere in the first 200 outputs (both word and byte orders); random() TYPE_3 as 20 consecutive bytes
  (top byte, low byte, bits 15–8) anywhere in the first 200 outputs, both byte orders. Planted controls found. hits=0.
  mrand48 needs no session sweep: the seed-free brute (strides 1–64) already covers every seed and every draw count.

## Base-point fingerprint and bit-reversal readings (29 Dec 2026)
- Top-bit fingerprint of Gx and Gy for all ten NIST binary curves, right-aligned 32-bit words, polynomial AND normal
  basis: no curve shows the 31-in-32 pattern of the binary seeds, so the binary base points were not drawn as lrand48 words.
- Derived-bit check on B-163/SEED/XKEY: bit 31 of each word is not parity(low 31), bit 0, bit 30 or a size threshold; it
  equals the word index parity (set on words 0, 2, 4), i.e. set at bit positions 159, 95, 31 and clear at 127, 63 in all three.
- Per-word (rev32) and per-byte (rev8) bit-reversal readings, both word orders: unknown-constant fits mod 2^32/2^31,
  lrand48 (31-bit), mrand48, drand48 top-byte lattice; and 64-bit-chunk reversal against MMIX/PCG multipliers: none.
