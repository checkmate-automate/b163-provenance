# Hashes of Unix time_t at one-second resolution against the B-163 seed, over a window wider than
# hashsweep2.c's (1 Jun 1998 - 9 Jun 1999). Same five target orientations as round 3 (hashsweep3.c).
# Covers the numeric clock a C program hashes after t=time(NULL); dates.py covers written date strings.
# Usage: timestamps.py [start] [end]   ISO dates, end exclusive; default 1997-01-01 2001-01-01
import hashlib, datetime, sys, time

T = 0x85e25bfe5c86226cdb12016f7553f9d0e693a268

def orientations(t):
    b = t.to_bytes(20, 'big')
    return [('seed', b),
            ('byte-rev', b[::-1]),
            ('bit-rev', int(bin(t)[2:].zfill(160)[::-1], 2).to_bytes(20, 'big')),
            ('bits-in-bytes', bytes(int(f'{x:08b}'[::-1], 2) for x in b)),
            ('nibble-swap', bytes(((x & 15) << 4) | (x >> 4) for x in b))]

ENC = [('text', lambda t: str(t).encode()),
       ('be4', lambda t: t.to_bytes(4, 'big')),
       ('le4', lambda t: t.to_bytes(4, 'little')),
       ('be8', lambda t: t.to_bytes(8, 'big')),
       ('le8', lambda t: t.to_bytes(8, 'little'))]

ALGOS = ['sha1']
if 'ripemd160' in hashlib.algorithms_available:
    ALGOS.append('ripemd160')
else:
    print('ripemd160 unavailable in this build; sweeping without it')
ALGOS.append('sha256')          # truncated to 20 bytes, as in dsa_seeds.py

d0 = sys.argv[1] if len(sys.argv) > 1 else '1997-01-01'
d1 = sys.argv[2] if len(sys.argv) > 2 else '2001-01-01'
# UTC explicitly: bare fromisoformat().timestamp() is local time, which would make the swept window
# depend on the runner's timezone and the result irreproducible elsewhere.
utc = lambda s: int(datetime.datetime.fromisoformat(s).replace(tzinfo=datetime.timezone.utc).timestamp())
t0, t1 = utc(d0), utc(d1)
assert t1 > t0, 'empty window'

new, sha256 = hashlib.new, hashlib.sha256
def digest(algo, v):
    return sha256(v).digest()[:20] if algo == 'sha256' else new(algo, v).digest()

# Known-answer test on "abc" per algorithm, with the expected values written out rather than computed.
# The planted controls below cannot catch a wrong hash, because they are built with digest() itself;
# only a published vector can. (Same reason hashsweep2.c checks the SHA-0 test vector.)
KAT = {'sha1': 'a9993e364706816aba3e25717850c26c9cd0d89d',
       'ripemd160': '8eb208f7e05d987a9b044a8e98c6b087f15a0bfc',
       'sha256': 'ba7816bf8f01cfea414140de5dae2223b00361a3'}   # SHA-256("abc") truncated to 20 bytes
for a in ALGOS:
    got = digest(a, b'abc').hex()
    assert got == KAT[a], f'{a} known-answer test failed: {got} != {KAT[a]}'
print('known-answer tests passed:', ', '.join(ALGOS))

targets = {d: name for name, d in orientations(T)}
# One planted control per algorithm and encoding, at distinct clocks inside the window, so a broken
# path in any single combination shows up as a missing control rather than a silent null.
pairs = [(a, e_name, e) for a in ALGOS for e_name, e in ENC]
assert t1 - t0 > len(pairs), 'window too short to plant controls'
for i, (a, e_name, e) in enumerate(pairs):
    tc = t0 + (i + 1) * (t1 - t0) // (len(pairs) + 1)
    targets[digest(a, e(tc))] = f'CONTROL {a}/{e_name} {tc}'

hits = []
n = 0
start = time.time()
for algo in ALGOS:
    for enc_name, enc in ENC:
        s = time.time()
        for t in range(t0, t1):
            d = digest(algo, enc(t))
            if d in targets:
                hit = (algo, enc_name, t, targets[d])
                hits.append(hit)
                print('  ***', *hit, flush=True)
            n += 1
        print(f'  done {algo}/{enc_name} in {time.time()-s:.0f}s', flush=True)

found = {h[3] for h in hits if h[3].startswith('CONTROL')}
real = [h for h in hits if not h[3].startswith('CONTROL')]
missing = [name for name in targets.values() if name.startswith('CONTROL') and name not in found]
print(f'\nwindow {d0}..{d1} = {t0}..{t1} ({t1-t0:,} s)  encodings {len(ENC)}  algos {ALGOS}')
print(f'hashes {n:,} in {time.time()-start:.0f}s')
print(f'controls {len(found)}/{len(pairs)} recovered')
for m in missing:
    print('  MISSING', m, '-- that path is not searching correctly')
print('hits', real if real else 'none')
if missing:
    sys.exit(1)
