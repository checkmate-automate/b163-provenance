# B-163 seed provenance: tests and results

Ashok Monks, December 2026. Reproducible negative results on the origin of the NIST B-163
(sect163r2) seed `85E25BFE5C86226CDB12016F7553F9D0E693A268`, the one NIST curve seed left
unexplained by Anthropic's 16 Oct 2026 result (lrand48 seeded from Unix time), plus the
documentary timeline of the curve. Everything here is code that runs with planted controls;
every number in the ledger comes from a script in this folder, except the hashed-phrase sweep, which is listed for completeness and marked as not included.

Prior work this builds on and does not re-claim: Anthropic (Oct 2026: the nine lrand48 seeds,
six FreeLIP base points, P-224/P-256 skipped candidates); Valsorda (bounty, Go reimplementation,
undocumented-filter note); Shumow, `base-point-origins` and `ECDSA-Origins-Revealed-Followup`
(K-163 126-bit half-point, secp*k1 shared half-generator with Heninger–Scholl, secp160 prefix,
session alignment and root convention); Hamadeh, `certicom-generators` (19 Oct 2026: the
c2pnb163 v1/v2/v3 start chain, the 46-digit c2tnb191/239 start string, sect113 starts, further
reuse); Mingus (Oct 2026: half-G survey, RNG exclusions, scan-and-double generators).
Anything below that overlaps those is a reproduction and is marked as such.

Companion repository: [certicom-seed-provenance](https://github.com/checkmate-automate/certicom-seed-provenance) — the Certicom seed-recycling study and, in its `kea/` folder, the KEA test-vector result (the 1998 NSA KEA exponents are the first twenty outputs of an unseeded 4.3BSD `rand()`), whose interleaving lesson drives the `generators/stride/` tests here.

## 1. The nine known seeds reproduced (`generators/nistgen.c`)

Both pipelines reconstructed exactly: prime curves take 20 bytes per candidate, each byte
`lrand48() >> 23`, clock = Unix time; binary curves take five `lrand48()` words per candidate
stored as 32-bit big-endian words (bit 31 of each word 0), clock halved. All nine seeds come
out at Anthropic's clock values and candidate indices with no RNG consumption between
candidates (`./nistgen` prints the table). `./nistgen scan LO HI DEPTH` searches a clock range.

Packing signature: the top bit of each of B-163's five 32-bit words is 1,0,1,0,1, and no
byte is zero. Raw lrand48 words have bit 31 clear; a 64-bit `long` layout would give zero
bytes. So B-163 is not raw lrand48 output under the documented packing, under any clock or
candidate index, nor under the 16/32/64-bit storage layouts tested. Transformations of lrand48
output (hashing, editing, re-encoding) are excluded only to the extent of the tests in
sections 2 and 3.

## 2. Ledger of generator searches on the seed (all negative for B-163; controls found)

| Family | Method | Space | Result |
|---|---|---|---|
| drand48, both pipelines | exact simulation | clocks 1 Jan 1997–31 Dec 1999 full and halved, depth 35k | 9 known seeds re-found; B-163 none |
| 53 LCGs (ANSI, MSVC, Borland, NR, VAX, RANDU, MMIX, Java, Turbo Pascal, VB, NAG, Cray ranf, Fishman, ...) | truncated-state lattice (LLL+Babai), chunkings 4–64 bits, strides, byte/bit transforms | 2.45M configs (`wide163.py`, `more_gens.py`) | known states re-found (incl. Java alias of drand48); B-163 none |
| unknown multiplier, whole-state outputs | direct solve, chunkings 8–53 bits, 20 moduli | 6,600 tests (`unknown_a.py`) | control 48271 recovered; none |
| irregular output gaps | lattice with arbitrary positions, gap patterns 1–6 both orders | 1,296 patterns (`gaps.py`) | known B-seeds only at (1,1,1,1); none |
| masked top bit | clear bit 31, all 120 word orders, gaps 1–3 | 9,720 tests | none |
| FreeLIP 1992 (p=2^89−1, g=3^101) and 1998 (p=2^107−1, g=3^121) `zrandom`/`zrandomb` | Mersenne-prime lattice, NBITS 26/30/62, widths 4–40 | `lip.py` | controls found; none (widths 1–2 at information boundary, infeasible) |
| Maple/decimal-chunk LCGs | 1,800 tests (`maple.py`) | none |
| FIPS 186 App. 3.1 G(SHA-1) | XKEY in six layouts, keys 0..2^24 and timestamps 1997–99 (`g186.c`) | none |
| MT19937 (1998 `sgenrand` 69069; 2002 `init_genrand`) and RC4 (five integer keyings) | every byte offset, forward and reversed | seeds 0–2^20; clocks Apr 1998, Feb 1999, May–Jul 1999, May 1997–Apr 1998, full and halved, depth 1024/512 (`nl.c`, `b163search.c`) | selftest PASS; none |
| NTL 5.1a `SetSeed`/arc4 (exact port) | default seed 0 at 200 MB, seeds 0–2000 at 1 MB, 0–2^20 at 8 KB, clocks 1997–99 at 1 KB, RandomLen top-bit variant (`ntlrng.c`) | control found; none |
| Hashed phrases / OIDs | 1.1 billion SHA-1/RIPEMD candidates. Earlier run, code not included; treat as unverified here | none |
| Hashed generator output at arbitrary clocks | SHA-1 of the first 20 candidates of drand48 (prime packing, binary packing BE/LE, hex of prime packing) and glibc random() (bytes, LE words) seeded from every second 1 Jun 1998 – 9 Jun 1999, full clock and halved clock, plus SHA-1 of the decimal clock and of ctime(); targets the seed, its byte reversal and its bit reversal (`hashsweep.c`; controls planted and found) | 3.2×10^7 + 1.6×10^7 clock values, ~4×10^9 hashes | none |
| Iterated hashes and increments from the corpus | SHA-1^k(x), x+k and SHA-1(x+k) for k ≤ 10^6 from 118 values: all 102 distinct Certicom seed roles, the 14 NIST/X9.62 seeds, the DSA example seed, and a, b, order and G of the six 163-bit curves (`chains.c`, `chains_corpus.txt`) | 3.5×10^8 hashes | none |
| Date and time strings | SHA-1, double SHA-1, RIPEMD-160, with newline, upper and lower case, of every date 1997–1999 in 28 formats with seven prefixes (`dates.py`) | 1.29M strings | none |
| Hashed numeric clock, wide window | SHA-1, RIPEMD-160 and SHA-256[:20] of `time_t` as decimal text and as 4- and 8-byte BE/LE, at one-second resolution, against the seed and its four reorientations (byte-reversed, bit-reversed, bits-within-bytes, nibble-swapped) (`timestamps.py`; per-algorithm known-answer tests, one planted control per algorithm x encoding) | 1.26×10^8 clock values, 1.89×10^9 hashes, 1 Jan 1997 – 1 Jan 2001 UTC; widens `hashsweep2.c`'s 1 Jun 1998 – 9 Jun 1999 window | controls 15/15 recovered; none |
| Unaligned chunkings | the seed and its reversals read as a bit string with offsets 0..w−1, chunk widths 8–32, as top-w or low-w bits of lrand48/mrand48 outputs, truncated-LCG lattice with the LCG reduced mod 2^(shift+w) (`unaligned.py`; two planted controls recovered) | ~4,500 lattices | none |
| Prefix-only lattices (tail free) | first 16 bytes / first 4 words of the seed and its reversals, seven LCGs (drand48, MSVC, ANSI C, BSD, VAX, MMIX, NR ranqd1), byte windows and 31/32-bit words (`prefix_lattice.py`; two planted controls recovered) | ~400 lattices | none |
| Hashed generator output, extended hashes and inputs | as the row above but SHA-1, SHA-0, RIPEMD-160 (full match) and MD5 (16-byte prefix match) of: drand48 and random() candidates (depth 10), decimal clock, ctime(), time_t as 4/8-byte LE/BE, 48-bit srand48 state LE/BE; 1 Jun 1998 – 9 Jun 1999, full and halved clock (`hashsweep2.c`, `sha0.h`; controls found, SHA-0 test vector checked) | 4.8×10^7 clock values, ~2×10^9 hashes | none |
| Hashed binary-packing candidates to depth 300 | SHA-1 of candidates 1–300 (five lrand48 words, BE and LE) for every halved-clock value 1 Jun 1998 – 9 Jun 1999, covering the accepted-candidate indices of the real sessions (#32–#155) (`deep.c`; control at B-233's clock and index found) | 1.6×10^7 clocks × 300 × 2 ≈ 10^10 hashes | none |
| Extended corpus chains | as the chains row, from 139 further values: June-edition normal-basis and X9.62-basis values and the withdrawn K-163 point, 160-bit truncations/shifts of every 163-bit quantity of the seven 163-bit curves, and the worked-example scalar corpus (X9.62, GEC 2, X9.63, NIST vectors) (`chains_corpus_extended.txt`) | 4×10^8 hashes | none; no direct equality or 16-digit substring either |
| Self-referential document hashes | SHA-1, double SHA-1, RIPEMD-160, MD5-prefix of every line, line pair, triple, paragraph, curve block, hex token and hex run of the June (sci.crypt), July (PDF), .ps and .doc texts under ten normalisations (`docs_hash.py`) | 2.06×10^7 hashes | none |
| Increment window and alternative bit orders (round 3) | the sweep above rerun with five target orientations (seed, byte-reversed, bit-reversed, bits reversed within bytes, nibble-swapped) and an 18-byte match that covers the whole increment window (see §3b), with Macintosh-1904, FILETIME, VMS, DOS-packed and millisecond clocks and decimal lrand48 strings as further inputs (`hashsweep3.c`); chains from 242 corpus values and the date strings under the same five orientations (`chains5.c`, `chains_corpus_all.txt`) | 4.8×10^7 clock values; 2.4×10^8 chain hashes | none |
| DSA-world seeds | FIPS 186 App. 5 example SEED, counter, p, q, g, x, k, y, r, s, App. 3 XKEY in six encodings through SHA-1, double SHA-1, RIPEMD-160, SHA-256[:20]; SHA-1(SEED+offset) for 2^20 offsets, U-xor for 4,096 (`dsa_seeds.py`) | none; B-163 seed as a DSA SEED gives composite q at step 0 |
| Round 4: stride increment models | neighbour validity of seed±400 (GNB-converted, 163-bit) under increment strides 1–256 (`round4/r4_fast.py`) | 801 curves counted | acceptable neighbours at −383, −307, −182, +73, +154, +387; a stride-1 or stride-2 generator has a start window of 182; strides ≥3 have none within 400 — every window lies inside the 18-byte match used in round 3 |
| Round 4: sibling seeds read naively and at 163 bits | B-233…B-571 seeds expanded without the GNB step at their own size, and expanded at 163 bits with the GNB step (`round4/r4_fast.py`) | 9 curves | all invalid: the GNB step is required for every B-curve, and no sibling seed is a 163-bit seed |
| Round 4: normal-basis convention | which cyclic shift / bit order of the NB coordinate vector makes expansion(seed) convert to the published b, for all five B-curves (`round4/r4_fast.py`) | 2×m conventions per curve | exactly one for each curve, the same one (forward order, shift 0): B-163 was read under the same convention as its siblings |
| Round 4: the seed through a basis change | seed and seed≪3 converted NB→poly and poly→NB, tested for the lrand48 packing and the 31-bit-word / byte-prefix / byte-suffix drand48 lattices (`round4/r4_item2.py`) | 4 values × 3 lattices | none |
| Round 4: the seed as an x-coordinate | seed, seed≪3 and NB→poly(seed) as x on sect163r2, sect163r1, sect163k1, c2pnb163v1/2/3; where on the curve, small-multiple relation to the published G both ways, k ≤ 4096 (`round4/r4_item3b.py`) | 15 readings | seed≪3 lies on sect163r2 and on c2pnb163v1/2/3 (in the prime subgroup), seed lies on sect163r2 and sect163k1 (cofactor part), NB→poly(seed) on sect163r1 and sect163k1 — as expected for random x (half of all x are on a given curve); no small-multiple relation to any G |
| Round 4: hash-of-seed base points | x of G, G/2 and G/4 of all five B-curves (both bases) against SHA-1 expansions of seed+c and seed‖c, c < 65536, and the FreeLIP direct-x model (`round4/r4_item4.py`) | 5 curves × 65536 × 2; 50,760 FreeLIP tests | none |
| Round 4: the withdrawn June K-163 point | bit lengths, lrand48 packing and lattices of the June point and its half- and quarter-points in both bases; scan origin; small-multiple relation to Certicom's K-163 G, k ≤ 2^14 (`round4/r4_item5.py`) | 10 coordinates | no fingerprint, no scan origin (previous usable x at −1 / −4 / −12), no relation |
| Round 4: seed at the classic ONB sizes | the seed's X9.62 expansion at m = 155, 162, 173, 179, 191, 194, 196, 209, 210, 230, 233 read in a constructed type-1 or type-2 optimal normal basis (and naively), curve y²+xy=x³+x²+b counted with PARI (`round4/r4_item6.py`; control: B-233 validates under the constructed type-2 ONB) | 22 curves | none; 185 has no ONB and was not tested |
| Round 4: combinations of sibling values | SHA-1 of concatenations and XORs of pairs and triples of the nine sibling seeds, the June K-163 values and their reversals, 18-byte match under five orientations (`round4/r4_item8.py`) | 228,462 hashes | none |
| Round 4: hashed session streams, 18-byte window | SHA-1, SHA-0, RIPEMD-160 and MD5-prefix of the first 500,000 prime-pipeline, hex-string, binary-BE and binary-LE candidates of each of the nine known sessions, five orientations with the 18-byte window (`round4/sessions18.c`; planted control) | 1.8×10^7 candidates × 4 hashes | none |
| Round 5: cofactor-4 reading | the seed's own b with a=0 (N = 4·prime?) as well as a=1 (`round5/r5_fast.py`) | 2 counts | a=0 gives N with neither N/2 nor N/4 prime; the seed validates only as NIST read it |
| Round 5: forward chains from B-163 | SHA-1ⁿ (n ≤ 10⁶), double SHA-1, RIPEMD-160, binary and hex-string chains, from the seed in five orientations, against the 102-value seed corpus and the 242-value chain corpus, 18-byte prefix (`round5/r5_fast.py`) | 1.65×10⁷ hashes | none: no other seed is a hash of B-163 |
| Round 5: raw proximity | seed in five orientations within ±2²⁴ of any corpus value, or sharing its first 18 bytes (`round5/r5_fast.py`) | 5 × 240 | none |
| Round 5: Park–Miller / Lehmer LCGs | x_{n+1} = a·x_n mod 2³¹−1 for a ∈ {16807, 48271, 69621, 40692, 630360016, 742938285, 950706376, 1226874159, 62089911, 1343714438}: full 31/32-bit words as consecutive outputs (`r5_fast.py`), top byte and top 16 bits of consecutive outputs by truncated-LCG lattice with prime modulus, three byte offsets, five orientations, planted controls (`round5/r5_pm_lattice.py`) | 10 multipliers × 5 × 3 × 2 | none (low-bit packings not tested: not a truncation model) |
| Round 5: FIPS 186 App. 3.1 and 3.2 with test keys | x = G(t, XKEY + XSEED): G from SHA (App. 3.1; control = App. 5 example) and G from DES (App. 3.2, transcribed from the text, no public vector exists); XKEY ∈ {0, 0123456789ABCDEF…, FEDCBA98…, App. 5 XKEY, App. 5 SEED, all-ones, two short DES keys}, XSEED = every second 1 Jan 1998 – 1 Jul 1999 in four placements, also t = XKEY (`round5/r5_g186.c`) | 4.7×10⁷ s × 8 keys × 4 × 3 = 4.5×10⁹ | none |
| Round 5: Java SHA1PRNG (JDK 1.1/1.2) with setSeed(long) | output = SHA-1(SHA-1(8-byte seed)); seeds = Unix seconds and seconds×1000, big- and little-endian, 1996–2000 (`round5/r5_fast.py`) | 5×10⁸ | none (millisecond-resolution seeds not swept) |
| Round 5: relaxed acceptance (h ≤ 4) | the ±400 neighbour sweep rerun accepting N = 4·prime (`round5/r5_item7.py`) | 801 counts | no h = 4 neighbours; for a = 1 (trace 1) N ≡ 2 mod 4 always, so the relaxation is vacuous — the stride-1 start window stays 182 |
| Round 5: Numerical Recipes ran0–ran3 | NR 2nd-ed. ran0 (idum = t), ran1, ran2, ran3 (idum = −t), 20 bytes as ⌊256·r⌋ and ran0's top state byte, every second 1996–2000, five orientations, planted control (`round5/r5_nr.c`) | 1.26×10⁸ s × 5 streams | none |
| Round 5: Python 1.5.2 whrandom | Wichmann–Hill; time seeding collapses the state to 2²⁴ triples (x, y, z ∈ 1..255), all enumerated; bytes as int(random()·256) and int(random()·255); planted control (`round5/r5_wh.c`) | 2²⁴ × 2 | none (explicit three-integer seeds not enumerated) |
| Round 5: SSLeay / OpenSSL 0.9.2b md_rand default seeding | pool replica from `crypto/rand/md_rand.c` at tag OpenSSL_0_9_2b (copy in `round5/md_rand_092b.c.txt`): RAND_seed of the stack MD_CTX, pid, uid, time, then RAND_bytes(20); MD5 and SHA-1 builds, 32-bit LE and BE layouts; uid ∈ {0, 100, 500, 1000}; 17 Apr 1998 15:00–16:00 UTC with pid ≤ 2000 and 1–9 Jun 1999 with pid ≤ 100 (`round5/r5_ssleay.c`) | 1.15×10⁸ + 1.25×10⁹ pools | none — **under the assumption that the uninitialised stack context and output buffer were zero and no /dev/urandom was read**; the replica could not be checked against a build of the original (see note), so this row is weaker than the others |
| Skipjack as a generator | Skipjack (implemented from the 29 May 1998 spec; `skipjack/sjspec.py` reproduces the spec's 32-round trace and SP 800-17 Tables 5–6 after whole-vector byte reversal) keyed with 6,708 structured keys (zero, ones, the spec test key, the KEA pad, single-bit, repeated-byte, 30 words/names, one key per day 1996–2000 as 32-bit time, all byte-reversed) in CTR (BE/LE counters) and OFB (two IVs), 65,536 blocks per stream; every byte-aligned 18-byte window against the B-163 seed (five orientations), the KEA q and the FIPS 186 App. 5 SEED (`skipjack/sjgen.c`, planted control) | 1.76×10⁹ blocks | none |
| Interleaving (stride) sweep: LCG family at strides 1–32 by lattice; MT19937 ×2 and glibc random() with 1995–99 and small seeds at strides 1–8 (generators/stride/) | B-163, SEED, XKEY | no hit (controls found) |
| Fresh-process model: default-seeded rand()/random()/drand48 family, any position < 2²², strides 1–64, word and byte packings (generators/stride/fresh.c) | B-163, SEED, XKEY | no hit (controls found) |
| Unknown-constant full-state LCG fit, any modulus 2³²/2³¹/2³⁰/2³¹−1/2³²−5, any stride, both orders (generators/stride/unknown_lcg.py) | B-163, SEED, XKEY | no (a,c) fits (control recovered) |
| mrand48/jrand48 seed-free, strides 1–64, both orders | B-163, SEED, XKEY | none |
| Sign-alternation lead: masked-bit-31 truncated-LCG fits; same-offset pair-difference lattice; human-randomness features; alternation-forcing word recurrences (generators/stride/) | B-163, SEED, XKEY | all negative (controls found); after audit, alternation demoted to an observation (SEED/XKEY are one sample; P ≈ 2⁻⁵) |
| Solver-audit batch: raw 48-bit state windows, contiguous 31-bit and 15-bit packings at every bit offset, byte-swapped masked words, curve-name hashes (generators/stride/solver_audit.py) | B-163, SEED, XKEY | no hit |
| Half-clock seeds (1990–2000) for MT19937/random(); rejection-draw sessions (raw + half clocks 1997–99, 200 outputs) for MT19937 words and random() bytes (generators/stride/session200.c) | B-163, SEED, XKEY | no hit (controls found) |
| FreeLIP binary base-point recipe with clock seeds (raw 1996–2000, halved) (basepoints/freelip/) | 184 binary base-point targets | no hit |
| Crossover with the whole standards corpus: longest shared bit-run of B-163 seed/b/Gx/Gy (both bases) vs 505 constants at any alignment (max 24 bits vs random 21–30); B-163 as hash/shift/XOR/sum/difference/SHA-1-concatenation of corpus values (generators/crossover/) | B-163 | none |
| CryptoLib 1.1 clock-seeded host RNG (SHA-1 of rand() words; BSD/SVR4/glibc, LE/BE) | B-163 seed, SEED, XKEY, both byte orders; raw and halved clocks 1991–94 and 1997–99 | 0 hits; planted control recovered | `generators/cryptolib/` |
| Crypto++ 2.1 `LC_RNG` byte-XOR of Park–Miller state (a=48271 default, a=16807 flag) | full 2³¹ seed space vs B-163 seed, SEED, XKEY, both orders | 0 hits; planted control recovered | `generators/cryptolib/lcrng.c` |
| Crypto++ 2.1 `RandomPool` with no input (zero pool, MDC<MD5>-CFB stir) | first four stirs vs B-163 seed, SEED, XKEY, both orders | no common substring | `generators/cryptolib/randpool_unseeded.py` |
| Direct text/number encodings of the seed (ASCII 8/7-bit, SIXBIT, 5-bit, RAD-50, base-26/27/36/37, decimal; 4 byte orders) | B-163 seed; SEED, XKEY as controls | nothing readable | `generators/phrases/direct.py` |
| No-counter five-word phrase sweep: anecdote family (SHA-1/SHA-0/RIPEMD-160), five-word grammar, all 5-tuples of the 64 commonest words (SHA-1) | seed, byte- and bit-reversed | 0 hits in 1.21 G; planted control recovered | `generators/phrases/phrases.c` |
| Scattered-draw scan: chunks in order with arbitrary gaps within 64 outputs of clock-seeded lrand48 / rand, 1996–2000 raw and halved, 8 chunkings | seed, both chunk orders | 0 hits; planted control recovered | `generators/scatter/scatter.c` |
| Unseeded-orbit positions (rand x₀=1, lrand48 default) of the seed's bytes and half-words | first 2²⁸ outputs | chance-level, non-monotone | `generators/scatter/orbit.c` |
| SMT (Z3) scattered-draw model: KEA control solves instantly, B-163 tractable case 'unknown' | rand half-words W=32 | inconclusive by construction | `generators/scatter/modelB.py` |
| Hex-digit (4-bit) packing: 40 outputs, 15 LCGs incl. MINSTD/RANDU/Maple, strides 1–8, 10 bit windows, both nibble orders, seed-free lattice | seed, byte- and bit-reversed; SEED, XKEY | none; planted control recovered | `generators/stride/nibble_sweep.py` |
| MIRACL brand()/irand() (SWB 37/24/14 and 21/6/8): quick-start stream, seeds 0–2²⁴, clocks 1996–2000 raw and halved; words LS/MS, bytes, nibbles | seed | 0 hits; planted control recovered | `generators/miracl/mscan.c` |
| Binary base points as lrand48 words (top-bit fingerprint, both bases); per-word/per-byte bit-reversal readings of B-163/SEED/XKEY; derived-bit checks | B-163, SEED, XKEY, NIST binary G | none |

B-163 seed statistics sit at the random mean (Hamming weight 80, 80 runs, longest run 9,
byte chi-square 12.8). Unrecoverable by design and therefore not excluded: X9.17 (3DES),
FIPS 186 App. 3.2 (DES), BBS, hardware noise, `/dev/random`, any keyed construction, a seed
hashed or edited with an unknown input, a hand-made value. Not tested and recoverable only
with far more compute: FIPS 186 App. 3.2 (DES-based G) and X9.17 with test or weak keys (a
small search after a careful port, not yet done); Java SHA1PRNG seeded from currentTimeMillis()
(3.2×10^10 millisecond values in the window, hours on two cores); the application-library generators of 1998–99 with low-entropy
self-seeding, in particular SSLeay/OpenSSL 0.9.x `md_rand` seeded only from time and pid
(~10^12 MD5 states), Crypto++ RandomPool, and Java SHA1PRNG (self-seeded from thread timing,
not recoverable).

## 3a. The seed itself: validity tests (`generators/seed_validity_tests.py`)

- Read directly as a polynomial-basis b (no normal-basis step), the seed's expansion gives an
  **invalid** curve under both 163-bit pentanomials; converted from the type-4 GNB it gives B-163.
  So X9.63-2001's statement that B-163 follows "the method in A.3.3.1" cannot be reproduced as
  written; the normal-basis step SEC 2 records is required.
- The seed validates at no other NIST size (binary 233–571 raw or GNB-converted; prime 192 and 224
  give composite orders for both roots; at 256, 384 and 521 the X9.62 step rejects it).
- Neighbours: seed+73 and seed−182 are the nearest acceptable seeds (41 of 4,000 within ±2000,
  density ≈1/98). A generator that increments the seed on failure is therefore **not excluded**: it
  would produce B-163 from any start in [seed−181, seed]. Since 181 < 2^16 those starts share the
  seed's first 18 bytes, and every hash comparison in round 3 matches on 18 bytes for that reason.

## 3b. Sibling base points (`basepoints/sibling_basepoint_fingerprints.py`)

None of the base points of B-233…B-571, nor their cofactor-2 preimages, nor the withdrawn June
K-163 point, shows the lrand48 word packing or solves as a drand48 lattice (31-bit words, or
top-8 bytes, prefix or suffix) in polynomial or normal basis. The B-curve base points were made by
something other than the seed program, for all five curves; B-163's G is not an outlier.

## 3. Post-processing of a would-be lrand48 seed (`postprocessing/`)

- Transcription errors on prime-pipeline candidates: 1–3 unknown bytes, nibble insert/delete,
  transpositions, ±1..2000: 7,981 variants (`post.py`), control (2 bad bytes) found, none.
- Hash of candidates: SHA-1, double SHA-1, RIPEMD-160, SHA-1 of hex, reversed, X9.62 expansion
  hi/lo, of 60,000 candidates × 10 sessions × both pipelines = 10.8M comparisons (`posthash.py`),
  control found, none.
- Would-have-been B-163: the 163-bit binary pipeline simulated for every halved clock second
  15:00–16:00 UTC 17 Apr 1998 (`wb.py`, results in the JSON files, `cmp.py` compares). The seed
  B-163 would have had at each real launch second: B-233's → `553d443b…a230` (#293),
  B-283's → `42f19838…9d65` (#55), B-409's → `00c4eb64…c410` (#160), B-571's → `5053c1f0…5ed9` (#91).
  Best similarity of any would-be seed to the published B-163 is at the best-of-1800 random level.

## 4. Session reconstruction (`sessions/`)

- Dropped-candidate census (`session_enum.py`, SEA early abort, both roots for p≡1 mod 4):
  P-192 no skips; P-256 skip #876; P-224 skips #777, #1485, #5736 and eight 225-bit candidates,
  accepted #7026. Reproduces Anthropic/Valsorda/Shumow; the property battery (n mod 3/4, trace,
  b<p/2, twist smoothness, n±1 factors, discriminant, embedding degree) separates nothing. Eight of the
  twelve unused valid P-224 candidates have n ≥ 2^224; a rule "n fits in L bits" removes exactly those and
  leaves the four positive-trace rejects. `sessions/extended/` (28 Dec 2026) starts the comparison against a
  neutral population drawn from far beyond the accepted index: order-free properties over 20,000 candidates
  per session show nothing; the long SEA run (`tier2_enumerate.py`) is left for the user's machine.
- Launch timing (`launch_timing.py`): the four binary launches (15:24:18, 15:27:44, 15:30:18,
  15:32:08 UTC) are 206/154/110 s apart with accepted candidates #155/#32/#60/#73. Sequential
  runs would need 1.3, 4.8 and 1.8 s per candidate at 233/283/409 bits against point-counting
  cost rising ~m^4 (no later timestamp bounds the B-571 session). Under that performance model the
  sessions ran concurrently, launched in ascending size at irregular intervals (whether by a
  person or a script is not determined). If a 163-bit job was launched in the same way, its
  launch would fall 2–4 min before 15:24, inside the simulated window, where no second yields
  B-163; and the packing signature excludes raw output at any launch. So B-163 is not the
  output of such a job; whether a 163-bit job was launched and discarded cannot be told.

## 5. Base points (`basepoints/`)

- Half-point / small-multiple scan of 40 binary curves (SEC 2, X9.62 c2*, WTLS): kG and G/k for
  k ≤ 2048/1024, halves and quarters (`scan.py`, `half.py`; `consolidate.py` builds the summary JSON,
  `cross.py` reports cross-curve relations; see `SCAN_README.md`).
  `common/bincurves.txt` lists 40 names; five WTLS names are OpenSSL aliases of curves already
  listed, so the results hold 35 distinct curves. Re-finds all published relations (Hamadeh's
  163-bit chain and 191/239 string, sect113 starts, Shumow's K-163 126-bit half, c2pnb163v1
  125-bit half); every other curve's minimum is 9–18 bits below field size. Reproduction; the
  one addition is the decimal-digit calibration of the 191/239 string, which is a single
  post-hoc comparison and should be read with that in mind.
- Scan-origin test for B-163 (`scan_origin.py`): G and both cofactor-2 preimages, in polynomial
  and normal basis, are 2^157–2^163 away from every natural start (0, seed, seed<<3, b in either
  basis, SHA-1(seed), the X9.62 expansion); the previous usable x below each coordinate is 1–11
  steps down, the random expectation. No Certicom-style scan origin in either representation.
- Wide FreeLIP sweep (`basepoints/freelip/`, 28 Dec 2026): Anthropic's base-point recipe (FreeLIP generator, 26-bit limbs)
  run over seeds < 2^26 for the ten NIST binary curves (Gx, Gy, half- and quarter-points, polynomial and normal basis;
  low-bits, high-bits and polynomial-reduction readings) and seeds < 2^22 for P-224..P-521 with the exact prime recipe,
  every discard and try count up to 760 limbs. Only the six published points (P-192 and five ANSI curves, at Anthropic's seeds and try counts) are found. Planted controls fire.
- Structural comparison of the seven 163-bit curves (`props.py`, `orders.py`, `lineage.py`):
  no isogenous or twisted pairs, pairwise gcds of orders smooth under 21 bits.

## 6. The two 1999 NIST editions (`editions/`)

`greg.py` / `greg2.py` / `june_normal_basis.py` / `iso_check.py` take the June 1999 values as quoted on sci.crypt (Greg, "NIST's ECC params", 24 Jul 1999; evidence E001b), the
only quotations of the June edition located during this investigation (no archived copy found; first capture under
csrc.nist.gov/encryption/ is 8 Sep 1999, CURVES.txt only as a 404 on 4 Dec 1999).
Greg does not say which edition he is quoting; the attribution to the June edition is an inference from
the K-163 point and the multi-basis layout, neither of which appears in the July edition, so the post
establishes directly only that these B-163 values were circulating by 24 Jul 1999.
B-163's June normal-basis b, Gx, Gy convert exactly to the July polynomial values and the June
X9.62-basis row is the final point converted: B-163 correct in all three bases, unchanged.
What is verified independently and what is assumed: the seed expansion and the normal-basis
conversions use only the seed, the field polynomial and the normal-basis matrix. For the X9.62
row, `greg.py` builds its field isomorphism from the two published b values (so it assumes their
correspondence and tests only G); `iso_check.py` removes that assumption by constructing all 163
isomorphisms from the roots of the P1363 polynomial in the X9.62 field and finds exactly one that
maps b to b and exactly one that maps G to G, the same one. The K-163 and B-163 orders and the
P1363 row are compared to OpenSSL's tables, which is a transcription check, not a derivation.
The June K-163 base point lies on K-163 only read in normal basis (prime-order subgroup), fails
in polynomial basis, and carried no basis label; July replaced it with Certicom's point and
dropped the multi-basis layout. That is what the July revision fixed.

## 7. Documentary record (`docs/`)

See `docs/timeline.md` (the 20 Sep 1998 X9.62 draft, which has Certicom's 163-bit curves and no
B-163; the empty Jan 1999 X9.63 draft; the June–July 1999 editions; X9.63-2001's attestation;
P1363 archive, Certicom v. Sony docket, rsa.com mirror), `docs/validation_record.md` (no ECDSA
algorithm validation before Oct 2004; the first three certificates, Oct 2004, all test B-163),
`docs/wanted.md` (documents that would settle the remaining questions) and `evidence/REGISTER.md`
(sources, retained copies, checksums).

## 8. Reading

Three observations stand: B-163's seed generates its published b under the normal-basis
construction, like its siblings; B-163 lacks the raw-output packing signature the other four
NIST random binary seeds carry; and B-163's seed, b and G are already present, unchanged, in
the June 1999 edition. Together they are evidence that B-163 has a generation history distinct
from B-233..B-571. They do not say who generated it, when (24 Jul 1999 is the confirmed upper bound and
June 1999 the probable one; the April 1998 sessions are not its source), why a different process was used, or
whether the difference has any security significance. No structure was detected under the
methods here; that is a statement about the tests, not a proof of randomness.

## Running

Python 3.11+, `pip install fpylll cypari2 sympy` (fpylll needs fplll; cypari2 needs PARI), and
`openssl` on PATH (curve parameters are read from `openssl ecparam`). C files build with
`gcc -O3 -march=native` (`b163search.c` adds `-fopenmp`). Quick checks:

    cd generators && gcc -O3 -o nistgen nistgen.c && ./nistgen          # nine seeds OK
    gcc -O3 -fopenmp -o b163search b163search.c && ./b163search selftest  # PASS
    cd ../sessions && python3 launch_timing.py
    cd ../basepoints && python3 scan_origin.py
    cd ../editions && python3 greg.py && python3 greg2.py
