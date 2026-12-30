# AT&T CryptoLib 1.1 (Lacy, Mitchell, Blaze, 1995) — clock-seeded host-RNG path

Source: `cryptolib_1.1.tar.gz` from ftp.funet.fi `/pub/crypt/cryptography/libs/`.

Without `TRUERAND`, `getrand.c` builds "really random" bytes as follows:

    srand((unsigned) time(0));                   /* once per process */
    word = (rand() << 16) | (rand() & 0xffff);   /* two rand() calls per word */
    byte = (unsigned char) shs(&word, 4)[0];     /* low 8 bits of h0 of SHA-1 (shs.c has the ROTL1) */

`bufToBig` makes `buf[0]` the least-significant byte. `clscan.c` reproduces this
for BSD 4.3 `rand()` (full state), SVR4 `rand()` ((x>>16)&0x7fff) and glibc
`random()` (TYPE_3), with the word hashed in little- and big-endian layout,
and compares the byte stream against the B-163 seed, the FIPS 186 SEED and
XKEY, in both byte orders, with a 5-byte early-match report threshold.

Seed ranges scanned (Unix seconds):

| range | meaning | hits |
|---|---|---|
| 662688000–773020800 | 1991-01-01 .. 1994-07-01 raw clock (SEED/XKEY era) | 0 |
| 331344000–386510400 | same, halved | 0 |
| 852076800–946684800 | 1997-01-01 .. 2000-01-01 raw clock (B-163 era) | 0 |
| 426038400–473342400 | same, halved | 0 |

Control: a vector planted at t=123456789 (BSD, LE) is recovered with all 20
bytes matched. No partial match of 5 or more bytes was reported for any target.

Also checked from the same directory: `skipjack.zip` (1999-03-30) is the
Rissanen/Tillotson/Barreto Skipjack cipher with a Win32 DLL wrapper, no KEA
material; `bnlib` (Plumb) contains no RNG.

Build: `gcc -O2 -o clscan clscan.c -lcrypto`; run `./clscan <t0> <t1>`.

## Crypto++ 2.1 `LC_RNG` (Wei Dai, 1996; same code through 3.x)

`crypto21.zip` from the same directory. `LC_RNG::GetByte()` steps a Park–Miller
generator (default a=48271, q=44488, r=3399; a=16807 only under
`LCRNG_ORIGINAL_NUMBERS`) and returns the XOR of the four bytes of the state.
Round 5 covered Park–Miller word and top-byte/top-16 truncations but not this
byte-XOR derivation, which has no lattice structure and needs the full seed
space. `lcrng.c` runs all 2³¹−1 seeds for both multipliers against the three
targets in both byte orders (≈10 s each). Planted control recovered at 20 bytes.
**0 hits, no partial of 5+ bytes.** Crypto++ 2.1 ships EC over GF(p) and GF(2ⁿ)
(ECBASIC, GF2N) but no curve-generation or seed code and no NIST/Certicom
curve files.

## Crypto++ 2.1 `RandomPool`, never seeded

`RandomPool` (PGP randpool.c design) starts with a zero pool and zero key, so an
instance that is read before anything is `Put()` into it emits a fixed stream:
`Stir()` runs MDC<MD5> in CFB over the pool twice. `randpool_unseeded.py`
reimplements it (MD5 compression checked against hashlib) and compares four
stirs of output (bytes 16..383 of each, as `Get()` returns them) against the
three targets in both byte orders. Longest common byte substring: 0, i.e.
below chance. The unseeded-generator reading that explained the KEA vector
does not transfer to this generator.

## Crypto++ 2.3, 3.0, 3.1, 4.0 (archives from funet)

`LC_RNG` is unchanged from 2.1 through 4.0 (a=48271 default, 16807 under the
flag), so `lcrng.c` covers every release of the period. `RandomPool` is
MDC<MD5> through 3.1 (same unseeded stream as 2.1, tested above) and switches
to MDC<SHA> in 4.0 (Nov 2000); `randpool_unseeded_v40.py` computes that stream
(SHA-1 compression checked against hashlib): no common substring with the
targets either. No release carries any corpus seed, curve name or KEA value
(`grep` over all five trees). The 4.0 ECDSA validation uses a toy 23-bit EC2N
curve, not a standard one.
