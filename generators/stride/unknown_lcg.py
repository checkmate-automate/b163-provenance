# Unknown-constant LCG fit: w[i+1] = a*w[i] + c (mod M) over the five words of each target, both word orders,
# both byte orders; power-of-two moduli solved 2-adically, prime moduli by inversion. A hit = (a,c) consistent with all five words.
T={'B163':0x85e25bfe5c86226cdb12016f7553f9d0e693a268,'SEED':0xd5014e4b60ef2ba8b6211b4062ba3224e0427dd3,'XKEY':0xbd029bbe7f51960bcf9edb2b61f06f0feb5a38b6,
   'CTL':None}
def words(v): return [(v>>(32*i))&0xffffffff for i in range(4,-1,-1)]
def bsw(x): return int.from_bytes(x.to_bytes(4,'big'),'little')
def fit_pow2(w,M):
    d1=(w[1]-w[0])%M; d2=(w[2]-w[1])%M
    if d1==0: return set()
    v=(d1&-d1).bit_length()-1
    if d2%(1<<v): return set()
    Mv=M>>v
    if Mv==1: return set()
    a0=((d2>>v)*pow(d1>>v,-1,Mv))%Mv; out=set()
    for t in range(1<<v):
        a=a0+t*Mv; c=(w[1]-a*w[0])%M
        if all((a*w[i]+c)%M==w[i+1] for i in range(4)): out.add((a,c))
    return out
def fit_prime(w,p):   # affine a*x+c mod p and multiplicative (c=0)
    out=set(); d1=(w[1]-w[0])%p; d2=(w[2]-w[1])%p
    if d1:
        a=(d2*pow(d1,-1,p))%p; c=(w[1]-a*w[0])%p
        if all((a*w[i]+c)%p==w[i+1] for i in range(4)): out.add((a,c))
    if w[0]%p:
        a=(w[1]*pow(w[0],-1,p))%p
        if all((a*w[i])%p==w[i+1] for i in range(4)): out.add((a,0))
    return out
# control: 5 words of a*x+c mod 2^32 with a=0xDEADBEEF|1... any odd a, stride-free
a,c=0x9E3779B1,0x7F4A7C15; x=0x12345678; cw=[]
for i in range(5): x=(a*x+c)%(1<<32); cw.append(x)
T['CTL']=sum(cw[i]<<(32*(4-i)) for i in range(5))
for n,v in T.items():
    w=words(v)
    for order,seq in (('MS',w),('LS',w[::-1]),('MS-bswap',[bsw(x) for x in w]),('LS-bswap',[bsw(x) for x in w[::-1]])):
        res=[]
        for name,M,sel in (('2^32',1<<32,lambda x:x),('2^31 low',1<<31,lambda x:x&0x7fffffff),('2^31 top',1<<31,lambda x:x>>1),('2^30 top',1<<30,lambda x:x>>2)):
            r=fit_pow2([sel(x) for x in seq],M)
            if r: res.append((name,[(hex(a),hex(c)) for a,c in r]))
        for name,p,sel in (('2^31-1',2**31-1,lambda x:x&0x7fffffff),('2^31-1 top',2**31-1,lambda x:x>>1),('2^32-5',2**32-5,lambda x:x)):
            r=fit_prime([sel(x) for x in seq],p)
            if r: res.append((name,[(hex(a),hex(c)) for a,c in r]))
        if res: print(n,order,res)
print('done')
