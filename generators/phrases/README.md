# Direct encodings and a no-counter five-word phrase sweep (30 Dec 2026)

Prompted by the recollection attributed to Solinas that the seeds came from
short English phrases (hashed), and by the question of whether a 1990s
mathematician might instead have packed text or digits straight into a number.

## direct.py: non-hash readings of the seed
Reads the B-163 seed (and FIPS 186 SEED / XKEY as controls) under 8-bit ASCII,
EBCDIC, packed 7-bit ASCII (all offsets), DEC SIXBIT and 6-bit a–z (all
offsets), 5-bit a–z (all offsets), PDP-11 RAD-50 (both word orders), base-26,
base-27, base-36, base-37 and decimal; each under big-endian, little-endian,
bit-reversed and nibble-swapped byte orders. Scored by dictionary words (dwyl
words_alpha, 370k entries, `words_alpha.txt` shipped alongside; the script refuses
to run without it) of length ≥3 in the decoded text. Best reading for
B-163: one accidental three-letter word; the controls score the same. Nothing
is readable. The decimal expansion (49 digits) has no digit run longer than 2.

## phrases.c: hashed five-word phrases, no counter
Targets: seed, byte-reversed seed, bit-reversed seed.
- Part A: the "Jerry deserves a raise" family, 12 subjects × 11 verbs × 17
  determiners × 22 objects, × 6 trailing variants (none, ".", " ", "!", "\n",
  ".\n") × case (as written, lower, UPPER) + a no-space form; SHA-1, SHA-0 and
  RIPEMD-160. 2.8 M hashes.
- Part B: five-word sentences [subject][verb][determiner][adjective][noun]
  from short lists built around the anecdote and the curve context (names,
  R21, NIST, Certicom, raise/promotion/bonus, seed/curve/field/Koblitz, …);
  as written and lower-case, with and without a period; SHA-1 and SHA-0.
  138 M hashes.
- Part C: every ordered five-tuple from the 64 most common English words,
  lower-case, single spaces, SHA-1. 1.07 G hashes.
Control: with SHA-1("Jerry deserves a raise.") planted as the target the sweep
reports it from both Part A and Part B. Real run: **no hit** in 1.21 G hashes
(7 m 40 s).

Scope note: this complements, and does not replace, the earlier 1.1 G
phrase-and-counter sweep whose code is not in this repository.
