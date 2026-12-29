import sys, itertools, random
import lcgscan as L
from lcgscan import stride_params
GENS=dict(L.GENS); GENS.update({'turbo_pascal':(134775813,1,32),'vb':(1140671485,12820163,24),'nag59':(13**13,0,59),
 'cray_ranf':(44485709377909,0,48),'derive':(3141592653,1,32),'fishman32':(1099087573,0,32),'ranqd_c0':(1664525,0,32),'vax_c0':(69069,0,32)})
SLOTS=[1,2,4,5,8,10,16,20,32,40]
def bits_of(b): return ''.join(format(x,'08b') for x in b)
def transforms(sb):
    yield 'plain', sb
    yield 'complement', bytes(x^0xff for x in sb)
    yield 'bitrev-in-byte', bytes(int(format(x,'08b')[::-1],2) for x in sb)
def chunkings(sb,S):
    bs=bits_of(sb); ch=[bs[i:i+S] for i in range(0,160,S)]
    for rev in (0,1):
        for inner in (0,1):               # reverse bits... no: reverse byte order inside a chunk when S is a multiple of 16
            if inner and S%16: continue
            c=[]
            for x in ch:
                if inner: x=''.join([x[k:k+8] for k in range(0,S,8)][::-1])
                c.append(int(x,2))
            yield (rev,inner), (c[::-1] if rev else c)
def scan(name,sb,maxstride):
    hits=[];tests=0
    for g,(a,c,B) in GENS.items():
        for S in SLOTS:
            for w in ((S,S-1) if S>=8 else (S,)):
                if w>B: continue
                ms=min(maxstride, 8 if S<=2 else maxstride)
                for s in range(1,ms+1):
                    A,C=stride_params(a,c,s,B)
                    for j in range(0,B-w+1):
                        for tn,tb in transforms(sb):
                            for od,ys in chunkings(tb,S):
                                tests+=1
                                r=L.solve(ys,w,j,A,C,B)
                                if r is not None and r!='UNDERDETERMINED':
                                    hits.append((name,g,S,w,j,s,tn,od,hex(r)))
    return tests,hits
if __name__=='__main__':
    ms=int(sys.argv[1])
    # planted control: nag59, 5-bit chunks from bit 30, stride 17, complemented, reversed
    a,c,B=GENS['nag59']; A,C=stride_params(a,c,17,B); x=random.Random(7).getrandbits(B)|1; ys=[]
    for _ in range(32): ys.append((x>>30)&31); x=(A*x+C)%(1<<B)
    bs=''.join(format(y,'05b') for y in ys[::-1]); ctl=bytes(int(bs[i:i+8],2)^0xff for i in range(0,160,8))
    t,h=scan('CONTROL',ctl,max(ms,17)); print('control tests',t,'hits',h,flush=True)
    t,h=scan('B-163',bytes.fromhex(L.SEEDS['B-163']),ms); print('B-163 tests',t,'hits',h,flush=True)
