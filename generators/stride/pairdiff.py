# Pair-difference test: if two values are the same positions of two streams of x <- a x + c (mod M), truncated to the
# top w bits, then the per-word differences are the top bits of delta*a^(ik) (carry +-1). Known a, unknown delta: brute the hidden low bits.
T={'B163':0x85e25bfe5c86226cdb12016f7553f9d0e693a268,'SEED':0xd5014e4b60ef2ba8b6211b4062ba3224e0427dd3,'XKEY':0xbd029bbe7f51960bcf9edb2b61f06f0feb5a38b6}
def words(v): return [(v>>(32*i))&0xffffffff for i in range(4,-1,-1)]
GENS={'drand48':(0x5DEECE66D,48,32,16),'drand48-31':(0x5DEECE66D,48,31,17),'bsd-rand':(1103515245,31,31,0),'vax':(69069,32,32,0),'ansi32':(1103515245,32,32,0),'msvc-hi16':(214013,32,16,16),'nr-ranqd1':(1664525,32,32,0)}
import itertools
hits=[]
pairs=list(itertools.combinations(T.keys(),2))
for p,q in pairs:
    wp,wq=words(T[p]),words(T[q])
    for order in ('MS','LS'):
        a1,b1=(wp,wq) if order=='MS' else (wp[::-1],wq[::-1])
        for gn,(a,sb,w,shift) in GENS.items():
            M=1<<sb; mask=(1<<w)-1
            d=[((x>>(32-w) if w<32 else x)-(y>>(32-w) if w<32 else y))&mask for x,y in zip(a1,b1)] if w<=32 else None
            # readings: for w=31 use low 31 bits of words
            if w==31: d=[((x&0x7fffffff)-(y&0x7fffffff))&mask for x,y in zip(a1,b1)]
            for k in range(1,65):
                Ak=pow(a,k,M)
                for t in range(1<<shift):
                    s=(d[0]<<shift)|t; ok=True
                    for j in range(1,5):
                        s=(Ak*s)%M; out=s>>shift
                        if ((out-d[j])&mask) not in (0,1,mask): ok=False;break
                    if ok: hits.append((p,q,order,gn,k,hex((d[0]<<shift)|t))); break
# control: two drand48 streams, seeds differing by delta, same offsets, stride 3, mrand48 words
A,M=0x5DEECE66D,1<<48
def stream(seed,n):
    x=seed; o=[]
    for i in range(n): x=(A*x+0xB)%M; o.append(x>>16)
    return o
sA=stream(0x1234ABCD330E,20); sB=stream((0x1234ABCD330E+0x9876543210)%M,20)
cp=[sA[3*i] for i in range(5)]; cq=[sB[3*i] for i in range(5)]
d=[(x-y)&0xffffffff for x,y in zip(cp,cq)]; Ak=pow(A,3,M); found=False
for t in range(1<<16):
    s=(d[0]<<16)|t; ok=True
    for j in range(1,5):
        s=(Ak*s)%M
        if (((s>>16)-d[j])&0xffffffff) not in (0,1,0xffffffff): ok=False;break
    if ok: found=True;break
print('control:',found); print('hits:',hits or 'NONE')
