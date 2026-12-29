# Mask bit 31 (and separately: take bits 30..0 as a 31-bit output, bits 31..1, bits 30..0 of complement) and test the
# five remainders as consecutive outputs of lrand48 (48-bit state, top 31 returned), rand()/random()-style 2^31 LCGs,
# and glibc random() — seed-free where possible — at strides 1..64, both word orders. Also XKEY and SEED.
T={'B163':0x85e25bfe5c86226cdb12016f7553f9d0e693a268,'SEED':0xd5014e4b60ef2ba8b6211b4062ba3224e0427dd3,'XKEY':0xbd029bbe7f51960bcf9edb2b61f06f0feb5a38b6}
A48,C48,M48=0x5DEECE66D,0xB,1<<48
def words(v): return [(v>>(32*i))&0xffffffff for i in range(4,-1,-1)]
readings={'low31':lambda x:x&0x7fffffff,'top31':lambda x:x>>1,'low31-not':lambda x:(~x)&0x7fffffff,'low31-neg':lambda x:(-x)&0x7fffffff}
def lrand48_fit(seq,k):   # state = seq[0]<<17 | t (t<2^17); stride k
    Ak=pow(A48,k,M48); Ck=0
    for _ in range(k): Ck=(A48*Ck+C48)%M48
    for t in range(1<<17):
        s=(seq[0]<<17)|t; ok=True
        for j in range(1,5):
            s=(Ak*s+Ck)%M48
            if (s>>17)!=seq[j]: ok=False;break
        if ok: return s
    return None
LCG31={'bsd-rand':(1103515245,12345),'glibc-type0':(1103515245,12345),'randu':(65539,0),'pm16807':None}
hits=[]
for n,v in T.items():
    w=words(v)
    for rn,f in readings.items():
        for order,seq in (('MS',[f(x) for x in w]),('LS',[f(x) for x in w[::-1]])):
            for k in range(1,65):
                r=lrand48_fit(seq,k)
                if r is not None: hits.append((n,rn,order,'lrand48',k,hex(r)))
                for gn,ac in LCG31.items():
                    if ac is None: continue
                    a,c=ac; M=1<<31; Ak=pow(a,k,M); Ck=0
                    for _ in range(k): Ck=(a*Ck+c)%M
                    if all((Ak*seq[j]+Ck)%M==seq[j+1] for j in range(4)): hits.append((n,rn,order,gn,k))
                # Park-Miller 16807 mod 2^31-1, stride k
                p=2**31-1; ak=pow(16807,k,p)
                if all((ak*seq[j])%p==seq[j+1] for j in range(4)): hits.append((n,rn,order,'pm16807',k))
# control: lrand48 stride 5 with bit 31 set on words 1,3,5
x=0x1234ABCD330E; o=[]
for i in range(30): x=(A48*x+C48)%M48; o.append(x>>17)
cw=[o[5*i]|(0x80000000 if i%2==0 else 0) for i in range(5)]
seq=[cw[i]&0x7fffffff for i in range(5)]
assert lrand48_fit(seq,5) is not None
print('control ok; hits:',hits or 'NONE')
