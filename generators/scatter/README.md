# Scattered draws, orbit positions, and an SMT attempt (30 Dec 2026)

Motivated by the KEA result (one rand() stream dealt round-robin to four values):
could B-163's bytes be irregularly spaced outputs of one stream, rather than
consecutive or evenly strided ones as every earlier test assumed?

## scatter.c — exhaustive scattered-draw scan over clock seeds
For every clock second 1996-01-01 .. 2000-07-01, raw and halved, seed lrand48
(`srand48`) and BSD rand (`srand`), generate 64 outputs, and test whether the
seed's chunks occur **in order with arbitrary gaps** inside that window (greedy
matching, exact for subsequence existence). Chunkings: lrand48 bytes (out>>23),
half-words (out>>15), mrand48 words; rand bytes (state>>23), low bytes, half
(state>>15), low half, V7 15-bit output. Both chunk orders. False-positive rate
≈ C(64,20)/256²⁰, negligible. Planted control (lrand48 bytes at 20 scattered
positions, seed 123456789) recovered. **0 hits** over 1.42 × 10⁸ clocks,
2 minutes on 2 cores.

## orbit.c — unseeded orbits
First occurrence of each of the seed's 20 bytes / 10 half-words in the first
2²⁸ outputs of unseeded rand() (x₀ = 1) and unseeded lrand48. A program that
drew from an unseeded stream, as the KEA program did, would show small,
increasing positions. Observed positions are at chance level (bytes in the
hundreds, half-words in the tens of thousands) and not monotone. Negative.

## modelB.py — SMT formulation (Z3) and what it can and cannot do
Known generator, unknown seed, unknown in-order selection of outputs within a
window. Controls: the KEA ra vector as BSD rand words solves in under a second
(the solver finds the stride-4 dealing unprompted); BSD rand half-words, 10
drawn from 32, solves in 16 s; BSD rand bytes time out at 4 min; lrand48
(48-bit state) times out at 10 min in both chained and closed-form encodings.
On B-163 the one tractable case (rand half-words, MS order, W=32) returns
"unknown" at 4 min. Conclusion: SMT is a structure-discovery tool for true
instances and does not deliver exclusions here; scatter.c is the exhaustive
version of the same question for clock seeds.
