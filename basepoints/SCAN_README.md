# Half-point and small-multiple scan of the SEC 2 / X9.62 / WTLS binary curves

Scope: the step listed as unrun in `base-point-origins/HANDOFF.md` ("Compute x(G/2) and small multiples for the SEC 2
binary curves, the ANSI X9.62 binary examples and the WTLS curves, and look for shared prefixes/suffixes").

Run 26 Dec 2026 with PARI/GP (cypari2) and pure-Python GF(2^m) arithmetic as an independent check of every relation.
Parameters from OpenSSL's curve table (40 binary curves: sect113–sect571 r/k, c2pnb163v1–c2tnb431r1, wtls1/3/4/5/10/11).

## What was computed
- For every curve: x(kG) for k ≤ K and x(G/k) (inverse in the prime-order subgroup) for k ≤ K, K = 2048 (1024 for the
  571-bit curves, 4096 for sect113–sect409r1 in a first pass; minima unchanged).
- Both doubling preimages of G (not only the subgroup one) and all four quartering preimages, computed with the
  half-trace and verified by doubling back to G (`half.py`).
- Cross-curve comparison of all 137,341 coordinates: shared 14-hex prefixes and suffixes, shared substrings ≥ 24 hex
  (anchored window search, extended to the full common run), and integer differences < 2^24.

## Relations found (all verified by doubling back to the published G; WTLS copies of the same curves omitted)

| Curves | Relation | Value | Status |
|---|---|---|---|
| c2pnb163v1, c2pnb163v3 | x(G_v1) = x of a half-point of G_v3, exactly | `7af69989546103d79329fcc3d74880f33bbe803cb` | Hamadeh, "The recycled numbers inside Certicom's curve generators", 19 Oct 2026 (certicom-generators repo); reproduced here |
| c2pnb163v2 | x of a half-point of G_v2 = the same value with the top byte 7a → 07 | `07f69989546103d79329fcc3d74880f33bbe803cb` | same |
| c2tnb191v1, c2tnb191v2, c2tnb239v1 | half-point x of v1; quarter-point x of v2 = same + 9; quarter-point x of 239v1 = `575715756` ‖ same 46 digits ‖ `12` (47 shared hex digits) | `3388477117474774774375771981418781cabe0477727714` | Hamadeh, 19 Oct 2026 (46-digit string shared across c2tnb191v1/v2/v3 and c2tnb239v1/v2); reproduced here. Addition: 44/48 hex characters are decimal digits (p ≈ 5·10⁻⁶ for random hex) |
| sect113r1, sect113r2 | G = 2·P with x(P) = 3 and x(P) = 2 | — | Mingus, Oct 2026 (Table 2); Hamadeh, Oct 2026 |
| sect131r1, sect131r2 | half-point x values differ by 2 | `10134db223421eb623422888a7879682` (+2) | Mingus (S₁₃₁) |
| sect193r1, sect193r2 | identical half-point x; 44 hex digits shared with x(G) of c2tnb191v1 | `23daf8a23206f9c4f299d7b21a9c369137f2c84ae1aa04` | Mingus (S₁₉₃); Hamadeh (191 match) |
| sect163k1 (K-163) | subgroup half-point x is 126 bits | `23e21d6019e1211f6bd47ec180256e97` | Shumow, Oct 2026 |
| c2pnb163v1 | subgroup half-point x is 125 bits | `13152a6b92ceb3...` (see JSON) | Hamadeh, Oct 2026 ("known") |

Every other curve's shortest coordinate over all multiples, inverse multiples, halves and quarters is 9–18 bits below
field size, which is the expected minimum of ~4,000 uniform samples. c2pnb272w1's apparent minimum (270 of 272 bits) is
forced by the subgroup trace condition, which fixes bit 270 ⊕ bit 268 = 1 in that basis; it is not an anomaly.

No shared prefix, suffix or substring ≥ 24 hex exists between any two distinct curves beyond the rows above, and no two
coordinates on distinct curves differ by less than 2^24 beyond the rows above.

## Reading
Every relation above is prior work (Hamadeh, Mingus, Shumow); this scan reproduces them independently from OpenSSL's parameter table with a second arithmetic implementation, and adds the multiples/inverse-multiples coverage to k = 2048 and the decimal-digit calibration. The 191/239 value and the 163-bit chain are the same construction already documented for secp*k1 (Heninger–Scholl–Shumow)
and for sect113/131/193 (Mingus): one hand-entered starting x reused across fields, followed by scan-and-double. The
191/239 constant is the first of these whose digits are overwhelmingly decimal, which ties the base-point construction to
the decimal-structure observations made elsewhere about these parameter sets.

## Files
- `scan.py` — PARI scan of kG and G/k per curve (`python3 scan.py K curve1,curve2,...`), writes `res_<curve>.json`
- `half.py`, `lib.py` — pure-Python GF(2^m) half/quarter points with doubling verification, writes `halfpoints.json`
- `cross.py` — cross-curve comparison over all computed coordinates
- `binary_basepoint_scan.json` — per curve: field size, Gx, K, minimum x sizes, x(G/2), x(G/4), both halves, all quarters
