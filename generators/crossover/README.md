# Crossover with the standards corpus (29 Dec 2026)

Question: given how much Certicom recycled seeds (exact copies, SHA-1-chain increments, edited copies sharing 70+ bit
runs at shifted alignments), does B-163 or any of its fields share anything with any constant in the 1990s corpus?

- `lcs.py` — corpus = every field (seed, A, B, Gx, Gy, order, prime/polynomial) of every OpenSSL curve (505 values) plus
  the FIPS 186 Appendix 5 values, the KEA test vector and the SHA-1 constants. Probes = B-163 seed, b, Gx, Gy (polynomial and
  normal basis) and n. Metric = longest common bit-run at any alignment, in forward, bit-reversed and complemented
  orientation. Excluding orders/primes/polynomials (structural zero runs), the longest run is 24 bits; 20 random 160-bit
  probes against the same corpus give 21–30. No Certicom-style shared run. ~1 min.
- `pairs.py` — B-163 (four orientations) as hash (SHA-1, MD5, SHA-1^2) of any single corpus value, as a shift of one, or
  as XOR / sum / difference / SHA-1 of the concatenation of any two (127,765 pairs): none.
