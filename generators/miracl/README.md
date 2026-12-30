# MIRACL brand()/irand() (Shamus Software, Michael Scott) — 30 Dec 2026

Prompted by Wozny (RIT 2008) using MIRACL's `schoof2` for binary-curve orders:
MIRACL was a plausible 1990s curve-generation environment. Its generator
(`mrcore.c`) is a Marsaglia–Zaman subtract-with-borrow with lags NK/NJ and init
stride NV: modern constants 37/24/14, and the 1990s constants 21/6/8 still
present as a comment in `miracl.h`. `bigrand(w,x)` builds a big number from
consecutive `brand()` 32-bit words, least-significant word first, and
`bigdig`/`bigbits` wrap it with rejection, so a 160-bit seed is 5–6
consecutive words at some stream offset. Without `irand()` the library starts
from a fixed quick-start state (0x55555555, 0x12345678, Fibonacci fill with
0x1379BDF1), i.e. an unseeded MIRACL program emits a fixed stream, the same
failure class as the KEA vector.

`mscan.c` tests, for both constant sets: the quick-start stream; `irand(seed)`
for seeds 0–2²⁴; and `irand(t)` for clocks 1996-01-01 .. 2000-07-01 raw and
halved. Match forms: 5 consecutive words LS-first or MS-first, 20 consecutive
low bytes, 40 consecutive low nibbles, any start in the first 256 outputs.
Planted control (irand(424242), LS-first words at offset 12) recovered.
**0 hits.** Not covered: the remaining 2³² − 2²⁴ non-clock seeds (≈ 8 h here).
