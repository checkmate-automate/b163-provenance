import hashlib, lcgscan as L
A,C,M=0x5DEECE66D,0xB,1<<48
T={bytes.fromhex(s):n for n,s in L.SEEDS.items()}
def stream(t):
    x=((t&0xffffffff)<<16)|0x330E
    while True:
        x=(A*x+C)%M; yield x>>17
def cands(t,binary,depth):
    g=stream(t)
    for k in range(depth):
        if binary:
            ws=[next(g) for _ in range(5)]; yield k+1,b''.join(w.to_bytes(4,'big') for w in ws)
        else:
            yield k+1,bytes(next(g)>>23 for _ in range(20))
def H(m):
    s=hashlib.sha1(m).digest()
    yield 'sha1',s; yield 'sha1sha1',hashlib.sha1(s).digest(); yield 'ripemd',hashlib.new('ripemd160',m).digest(); yield 'md5x',hashlib.md5(m).digest()+hashlib.md5(m+b'\x01').digest()[:4]
    yield 'sha1_hex',hashlib.sha1(m.hex().encode()).digest(); yield 'sha1_HEX',hashlib.sha1(m.hex().upper().encode()).digest()
    yield 'sha1_rev',s[::-1]
    # the X9.62 expansion output of this candidate, truncated/wrapped to 160 bits
    v=int.from_bytes(m,'big'); e=hashlib.sha1(m).digest()+hashlib.sha1(((v+1)%(1<<160)).to_bytes(20,'big')).digest()
    yield 'expand_hi',e[:20]; yield 'expand_lo',e[-20:]
sessions=[863711343,863966734,871002724,871696354,872952608,891607927,446413329,446413432,446413509,446413564]
n=0;hits=[]
# control: plant SHA-1 of P-256 candidate #1842's seed
T[hashlib.sha1(bytes.fromhex(L.SEEDS['P-256'])).digest()]='CONTROL'
for t in sessions:
    for binary in (0,1):
        for k,m in cands(t,binary,60000):
            for tag,d in H(m):
                n+=1
                if d in T: hits.append((T[d],tag,t,binary,k))
print('hashes',n); print(hits)
