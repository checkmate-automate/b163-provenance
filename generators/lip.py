# LIP (Lenstra) zrandom: x <- x*g mod p; output x mod b.  Test NIST seeds as consecutive outputs.
import sys, random
pass
import lcgscan as L
from fpylll import IntegerMatrix, LLL, GSO
VERS={'lip92':((1<<89)-1,pow(3,101,(1<<89)-1)),'lip98':((1<<107)-1,pow(3,121,(1<<107)-1))}
def solve(ys,W,p,g):
    ally=ys; n=min(len(ys),(p.bit_length()-W)//W+10); ys=ys[:n]; inv=pow(1<<W,-1,p)
    c=[(pow(g,i,p)*ys[0]-ys[i])*inv%p for i in range(n)]
    rows=[[pow(g,i,p) for i in range(n)]]
    for i in range(1,n):
        r=[0]*n; r[i]=p; rows.append(r)
    Bm=IntegerMatrix.from_matrix(rows); LLL.reduction(Bm); G=GSO.Mat(Bm,float_type='mpfr'); G.update_gso()
    half=(p>>W)>>1
    t=[(half-c[i]) for i in range(n)]
    co=G.babai(tuple(t)); z0=sum(int(co[i])*int(Bm[i,0]) for i in range(n))
    x=(ys[0]+(z0<<W))%p
    if x>>W!=z0 or z0<0: return None
    for y in ally:
        if x%(1<<W)!=y: return None
        x=x*g%p
    return (ys[0]+(z0<<W))
def bits(sb): return ''.join(format(b,'08b') for b in sb)
def layouts(sb):
    bs=bits(sb)
    for tn,tb in (('plain',bs),('bitrev',bs[::-1]),('compl',''.join('1' if ch=='0' else '0' for ch in bs))):
        for W in (26,62):
            for off in range(0,W):
                digs=[int(tb[i:i+W],2) for i in range(off,len(tb)-W+1,W)]
                if len(digs)*W<112: continue
                for order in ('le','be'):
                    d=digs[::-1] if order=='le' else digs
                    yield (tn,W,off,order),d
def scan(name,sb):
    n=0;hits=[]
    for ver,(p,g) in VERS.items():
        for lay,d in layouts(sb):
            n+=1; r=solve(d,lay[1],p,g)
            if r is not None: hits.append((name,ver,lay,hex(r)))
    return n,hits
# control: lip98, zrandomb-style 30-bit digits little-endian, 6 digits truncated to 160 bits
p,g=VERS['lip98']; x=random.Random(11).randrange(1,p); v=0
for i in range(7): x=x*g%p; v=(v<<26)|(x%(1<<26))
v&=(1<<160)-1
v&=(1<<160)-1
print('control',scan('CTL',v.to_bytes(20,'big')))
p,g=VERS['lip92']; x=random.Random(12).randrange(1,p); v=0
for i in range(20): x=x*g%p; v=(v<<8)|(x%256)
print('control2',scan('CTL2',v.to_bytes(20,'big')))
tot=0
for nm,s in L.SEEDS.items():
    n,h=scan(nm,bytes.fromhex(s)); tot+=n
    if h: print(nm,h)
print('tests',tot)
