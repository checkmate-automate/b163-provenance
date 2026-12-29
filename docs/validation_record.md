# Validation record for B-163

NIST's CAVP had no ECDSA algorithm validation before October 2004 (FIPS 186-2 permitted ECDSA
from February 2000 as "vendor affirmed" only). The first ECDSA certificates, from the historical
ECDSA validation list (csrc.nist.rip/groups/STM/cavp/documents/dss/ecdsahistoricalval.html):

| ECDSA # | Vendor / module | Date | Key generation curves | Signature curves |
|---|---|---|---|---|
| 1 | Certicom, Security Builder GSE Crypto Core 2.0 | 14 Oct 2004 | P-192, K-163, B-163 | all P, K, B |
| 2 | nCipher, algorithm library 4.0 | 12 Oct 2004 | P-192, K-163, B-163 | all P, K, B |
| 3 | SafeNet Luna PCI 4 | 12 Oct 2004 | K-163, B-163 | P-192, P-224, P-384, P-521, all K, all B |

Certicom's earlier FIPS 140 module (#316, Security Builder GSE, Windows/WinCE) lists AES, HMAC,
RSA, SHA-1 and Triple-DES only; no ECDSA.

Consequence: no *validated* implementation of B-163 exists between June 1999 and October 2004,
and the earliest NIST-issued ECDSA test material for the curve that this investigation located is the 2004 CAVS set (earlier NIST test vectors may exist outside the validation record). Certicom holds
certificate #1 but the earliest-dated certificates are nCipher's and SafeNet's (12 Oct 2004);
all three were in the same validation batch. This says nothing about unvalidated
implementations or vendor test vectors before 2004 (Certicom's SEC 2 carried the curve from
2000, and vendor-affirmed ECDSA was permitted from 2000); it only shows that the validation
record cannot corroborate any implementation of B-163 before October 2004.
