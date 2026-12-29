# Regenerate the P-256 session stream from the recovered clock seed, evaluate every candidate seed, record which valid ones were skipped.
import hashlib, sys, time, cypari2
pari=cypari2.Pari(); pari.allocatemem(2*10**9)
P=dict(p192=((1<<192)-(1<<64)-1,871696354 if False else 863966734,139,'3045ae6fc8422f64ed579528d38120eae12196d5'),
       p256=((1<<256)-(1<<224)+(1<<192)+(1<<96)-1,871696354,1842,'c49d360886e704936a6678e1139d26b7819f7e90'),
       p224=((1<<224)-(1<<96)+1,891607927,7026,'bd71344799d5c7fcdc45b59fa3b9ab8f6a948bc5'))
A,C,M=0x5DEECE66D,0xB,1<<48
def stream(t):
    x=((t&0xffffffff)<<16)|0x330E
    while True:
        x=(A*x+C)%M; yield (x>>17)>>23
def expand(seed,p):
    # X9.62 / FIPS 186-2 A.3.3.1: c from SHA-1 of seed, seed+1, ... take v = ceil(log2 p) - 160 bits ... 
    L=p.bit_length(); v=(L-1)//160; w=L-160*v-1  # standard: s=floor((L-1)/160), h=L-160s-1
    s=v; h=w
    sb=int(seed,16) if isinstance(seed,str) else seed
    H=hashlib.sha1(sb.to_bytes(20,'big')).digest(); c0=int.from_bytes(H,'big')
    W0=c0 & ((1<<h)-1); out=W0
    for i in range(1,s+1):
        out=(out<<160)|int.from_bytes(hashlib.sha1(((sb+i)%(1<<160)).to_bytes(20,'big')).digest(),'big')
    return out
name=sys.argv[1]; p,t,cnt,target=P[name]; L=p.bit_length(); lo=int(sys.argv[2]); hi=int(sys.argv[3])
g=stream(t); rows=[]; t0=time.time()
for k in range(1,hi+1):
    seed=bytes(next(g) for _ in range(20)); sh=seed.hex()
    if k<lo: continue
    c=expand(sh,p)
    # need b with b^2 c = -27 mod p
    if c==0: rows.append((k,sh,'c=0')); continue
    r=(-27*pow(c,-1,p))%p
    if pow(r,(p-1)//2,p)!=1: rows.append((k,sh,'nonsquare')); continue
    b=pow(r,(p+1)//4,p) if p%4==3 else int(pari.sqrt(pari.Mod(r,p)).lift())
    res=[]
    for lab,bb in (('root',b),('negroot',p-b)):
        E=pari.ellinit([pari.Mod(-3,p),pari.Mod(bb,p)])
        n=int(pari.ellsea(E,1))
        if n==0: res.append((lab,'composite-early')); continue
        prime=bool(pari.isprime(n)); res.append((lab,'prime' if prime else 'composite',n))
        if prime: print('k=%d %s seed=%s n_bits=%d p_bits=%d  %s'%(k,lab,sh,n.bit_length(),L,'<-- TARGET' if sh==target else ''),flush=True)
    rows.append((k,sh,res))
    if k%200==0: print('..',k,'%.0fs'%(time.time()-t0),file=sys.stderr,flush=True)
import json; json.dump(rows,open("%s_%d_%d.json"%(name,lo,hi),"w"))
