# Irregular spacing: seed words are drand48 outputs at positions 0, g1, g1+g2, ... (gaps 1..G), not necessarily consecutive.
import itertools, random
import lcgscan as L
from fpylll import IntegerMatrix, LLL, GSO
a,c,B=L.GENS['drand48']; M=1<<B
def solve_pos(ys,pos,w,j):
    """ys[i] = bits [j,j+w) of state at step pos[i]"""
    Mm=1<<(j+w); n=len(ys)
    A=[pow(a,p_,Mm) for p_ in pos]
    C=[]
    for p_ in pos:
        # c-term after p_ steps: c*(a^p_-1)/(a-1) mod Mm computed iteratively
        ci=0; Ai=1
        for _ in range(p_): ci=(a*ci+c)%Mm
        C.append(ci)
    rows=[A[:]]
    for i in range(1,n):
        r=[0]*n; r[i]=Mm; rows.append(r)
    Bm=IntegerMatrix.from_matrix(rows); LLL.reduction(Bm); G=GSO.Mat(Bm,float_type='mpfr'); G.update_gso()
    t=[]
    for i in range(n):
        k=(A[i]*(ys[0]<<j)+C[i]-(ys[i]<<j))%Mm
        t.append((1<<(j-1))-k)
    co=G.babai(tuple(t)); z0=sum(int(co[i])*int(Bm[i,0]) for i in range(n))
    if not 0<=z0<(1<<j): return None
    x=(ys[0]<<j)|z0
    for i in range(n):
        if ((A[i]*x+C[i])%Mm)>>j!=ys[i]: return None
    return x
def words(h):
    v=int(h,16); return [(v>>(32*(4-i)))&0xffffffff for i in range(5)]   # big-endian 32-bit words
G=6
pats=list(itertools.product(range(1,G+1),repeat=4))
print('gap patterns',len(pats))
# control: gaps (2,1,3,2), 31-bit words j=17, reversed order
x=random.Random(5).getrandbits(48); outs=[]
for _ in range(20): outs.append(x>>17); x=(a*x+c)%M
pos=[0,2,3,6,8]; ys=[outs[p] for p in pos]
print('control',solve_pos(ys,pos,31,17) is not None)
for nm,h in L.SEEDS.items():
    if not nm.startswith('B'): continue
    ws=words(h); hits=[]
    for order in ('fwd','rev'):
        ys=ws if order=='fwd' else ws[::-1]
        if any(y>>31 for y in ys): continue
        for pat in pats:
            pos=[0]
            for g in pat: pos.append(pos[-1]+g)
            r=solve_pos(ys,pos,31,17)
            if r is not None: hits.append((order,pat,hex(r)))
    print(nm,'hits',hits[:3],flush=True)
