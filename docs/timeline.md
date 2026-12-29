# Documentary timeline

- Oct 1994: IEEE P1363 Part 6 Draft 2 (Menezes, Qu, Vanstone; Mobius). In the Certicom v. Sony
  docket (Docs 48, 52, 54, 89) as prior art; the docket holds only pre-1996 material, no curve
  parameters.
- 13 May 1997: Federal Register notices announcing plans to revise FIPS 186 (RSA and EC signatures) and to develop a key-agreement FIPS, comments due 11 Aug 1997 (E029); 1997 comments on the public record (E027).
- May 1997 – Apr 1998: NSA generation sessions (Anthropic). Prime pipeline full clock; binary
  pipeline halved clock; four sessions launched 15:24–15:32 UTC 17 Apr 1998, overlapping in time (launcher undetermined), starting
  at 233 bits (see sessions/launch_timing.py).
- Jul 1998: P1363 sponsor-ballot approval (MSC minutes 13 Jul 1998, draft D7).
- 20 Sep 1998: X9.62 Working Draft (E021). Its 163-bit examples are Certicom's c2pnb163v1/v2/v3;
  B-163's seed appears nowhere in it. Its prime-curve seeds and example scalars are already the
  published ones. So as of Sep 1998 the X9 example set at 163 bits was Certicom's; B-163 was not
  part of it (which does not say B-163 did not yet exist).
- 8 Jan 1999: X9.63 Working Draft (E022): Annex K "Examples" empty, "to be added later".
- May 1999: date carried by the NIST first edition per Johnson–Menezes CORR 99-34, ref. [65] ("May 1999; revised July 1999") (E030).
- Jun 1999: NIST "Recommended Elliptic Curves for Federal Government Use", first edition. No
  archived copy located; the only quotations found are in the sci.crypt thread "NIST announces set
  of Elliptic Curves" (Google Groups id mFMukSsORmI; its June messages are retained as E001a and
  contain no parameters) and in the thread "NIST's ECC params", Greg's post of 24 Jul 1999 (retained as E001b), which carries the K-163 point and B-163 in three bases. Values printed in several
  bases; the K-163 base point printed in normal basis without a label.
- 14–16 Jul 1999: second edition (DVILASER output 14 Jul, PDF distilled 16 Jul). K-163 base point replaced by Certicom's; multi-basis layout dropped;
  B-163 seed, b and G unchanged and correct in all bases (editions/greg.py, greg2.py). The three
  Word file NISTReCur.doc is a FIPS 186-2 production file created 12 Aug and last saved 23 Aug 1999 (author A. Lee, last saved by E. Barker, E003); the csrc.nist.gov/encryption/ page of Oct 1999 heads the curve entry "August 1999" (E028). So the posted files are an August 1999 production of the July content.
- 8 Sep 1999: first Wayback capture under csrc.nist.gov/encryption/. The only non-AES paths
  captured there in 1999 are the index, ann1.txt, workshop.txt, skipjack-kea.htm, newcrypt.txt
  (302, not retained) and CURVES.txt, requested once on 4 Dec 1999 and 404. NISTReCur.* were not
  captured in 1999. CURVES.txt is the only curve-named path ever requested, so it is the likely
  name of the June ASCII file Dr Mike described on 16 Jun 1999 ("ascii and postscript"), gone by December.
- 30 Aug 1999: GEC 2 v0.2 (E025) already carries every example value of the Sep 1999 v0.3.
- 16 Sep 1999: SECG meeting hosted by NIST (E005); minutes p. 2: "NIST and NSA will see if they
  can assist in generating test vectors as well as verifying the existing". Since GEC 2's values were fixed by 30 Aug and unchanged in v0.3, any NIST/NSA involvement in them was verification at most. The same minutes rename GEC 1 to SEC 2; the Oct 1999 SEC 2 v0.6 PDF still carries /Title gec1.dvi.
- Sep 2000: Certicom SEC 2 lists sect163r2 (= B-163) alongside sect163r1, noting selection in
  normal basis and conversion.
- 2001: ANSI X9.63-2001 Annex J.4.1 (E023) publishes B-163 as its Example 3, "generated verifiably
  at random using the method described in Annex A.3.3.1", with no mention of the normal-basis
  step; a reader applying A.3.3.1 in the pentanomial basis does not obtain b. sect163r1 is Example
  2 with the "for historical reasons" bit-reversal note.
- Oct 2004: first ECDSA algorithm validations; first validated implementations of B-163 (docs/validation_record.md).

P1363 archive (grouper.ieee.org/groups/1363, 798 Wayback captures from Apr 1999): public pages
only; submissions and research-contribution lists hold no NSA/NIST entries and no curve
parameters. Live server returns 404 for groups/1363/ and groups/msc/MSC9910/. The rsa.com mirror
on ftp.arnes.si (2000) holds PKCS #13 material only, no P1363 drafts. theswissbay.ch mirrors only
the Jan 1999 X9.63 draft.
