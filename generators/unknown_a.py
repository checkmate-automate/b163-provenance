# Unknown-multiplier tests on full-width outputs: for word chunkings of the seed, test whether
# consecutive words satisfy x_{i+1} = a*x_i + c (mod M) for SOME a (and c), without knowing a.
import lcgscan as L, random, itertools
SEEDS=dict(L.SEEDS)
def words(sb,S,rev):
    bs=''.join(format(x,'08b') for x in sb)
    ch=[int(bs[i:i+S],2) for i in range(0,len(bs)-S+1,S)]
    return ch[::-1] if rev else ch
def test_mul(xs,M):      # x_{i+1} = a x_i mod M
    if any(x>=M for x in xs): return None
    try: a=xs[1]*pow(xs[0],-1,M)%M
    except ValueError: return None
    return a if all((a*xs[i])%M==xs[i+1] for i in range(len(xs)-1)) else None
def test_aff(xs,M):      # x_{i+1} = a x_i + c mod M, a,c unknown
    if any(x>=M for x in xs): return None
    d0=(xs[1]-xs[0])%M; d1=(xs[2]-xs[1])%M
    try: a=d1*pow(d0,-1,M)%M
    except ValueError: return None
    c=(xs[1]-a*xs[0])%M
    return (a,c) if all((a*xs[i]+c)%M==xs[i+1] for i in range(len(xs)-1)) else None
MODS={8:[256,251,128,127],10:[1024,1021],16:[65536,65521,32749,32768],20:[1<<20],31:[(1<<31)-1,1<<31],32:[1<<32,(1<<32)-5,(1<<31)-1,1<<31,(1<<31)-19],40:[1<<40],53:[(1<<53)]}
def xforms(sb):
    yield 'plain',sb; yield 'compl',bytes(x^255 for x in sb); yield 'bitrev',bytes(int(format(x,'08b')[::-1],2) for x in sb)
def scan(name,sb):
    hits=[];n=0
    for S,mods in MODS.items():
        for M in mods:
            for rev in (0,1):
                for tn,tb in xforms(sb):
                    xs=words(tb,S,rev)
                    if len(xs)<4: continue
                    # also allow dropping the first or last word (seed may hold 4 outputs + junk)
                    for sub in (xs, xs[1:], xs[:-1]):
                        if len(sub)<4: continue
                        n+=2
                        r=test_mul(sub,M)
                        if r is not None: hits.append((name,S,M,rev,tn,len(sub),'mul',hex(r)))
                        r=test_aff(sub,M)
                        if r is not None: hits.append((name,S,M,rev,tn,len(sub),'aff',tuple(map(hex,r))))
    return n,hits
# planted control: a=48271 mod 2^31-1, five full-state words, bit-reversed bytes, reversed order
p=(1<<31)-1; x=123456789; ws=[]
for _ in range(5): x=48271*x%p; ws.append(x)
bs=''.join(format(w,'32b').replace(' ','0') for w in ws[::-1])
ctl=bytes(int(format(int(bs[i:i+8],2),'08b')[::-1],2) for i in range(0,160,8))
print('control',scan('CONTROL',ctl))
tot=0
for nm,s in SEEDS.items():
    n,h=scan(nm,bytes.fromhex(s)); tot+=n
    if h: print(nm,h)
print('tests on NIST seeds:',tot,'  (hits printed above, if any)')
