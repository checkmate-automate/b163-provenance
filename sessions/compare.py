import cypari2
pari=cypari2.Pari(); pari.allocatemem(10**9)
src=open('session_enum.py').read().split('name=sys.argv')[0].replace("pari=cypari2.Pari(); pari.allocatemem(2*10**9)","")
ns={'pari':pari}; exec(src,ns); expand=ns['expand']
p224=(1<<224)-(1<<96)+1; p256=(1<<256)-(1<<224)+(1<<192)+(1<<96)-1
p384=(1<<384)-(1<<128)-(1<<96)+(1<<32)-1; p521=(1<<521)-1; p192=(1<<192)-(1<<64)-1
cases=[('P-224 skip#777',p224,'d00720e7691d403449c0d91be84bfb2c7501a267'),('P-224 skip#1485',p224,'18cfdbcbb825568171212bc1610a5b8a8004e5c4'),
('P-224 skip#5736',p224,'3c170a30ee6709df9b4c9ea0b6c1e95fcd6200ce'),('P-224 ACCEPT',p224,'bd71344799d5c7fcdc45b59fa3b9ab8f6a948bc5'),
('P-256 skip#876',p256,'50c71a63f911db7b2f31618ecf609d37154437f9'),('P-256 ACCEPT',p256,'c49d360886e704936a6678e1139d26b7819f7e90'),
('P-192 ACCEPT',p192,'3045ae6fc8422f64ed579528d38120eae12196d5'),('P-384 ACCEPT',p384,'a335926aa319a27a1d00896a6773a4827acdac73'),('P-521 ACCEPT',p521,'d09e8800291cb85396cc6717393284aaa0da64ba')]
pubb={p224:0xb4050a850c04b3abf54132565044b0b7d7bfd8ba270b39432355ffb4}
print('%-16s %4s %4s %4s %5s %5s %-7s %-9s %-9s %-6s %5s %5s %6s'%('case','n%4','n%3','t%4','n>p','b<p/2','twistLP','(n-1)LP','(n+1)LP','D sqpt','k>1e5','|t|b','bpar'))
for lab,p,seed in cases:
    c=expand(seed,p); r=(-27*pow(c,-1,p))%p
    b=pow(r,(p+1)//4,p) if p%4==3 else int(pari.sqrt(pari.Mod(r,p)).lift())
    E=pari.ellinit([pari.Mod(-3,p),pari.Mod(b,p)]); n=int(pari.ellcard(E)); t=p+1-n; tw=2*p+2-n; D=4*p-t*t
    def lp(x):
        f=pari.factor(x,10**7); m=int(pari.matsize(f)[0]); big=int(f[m-1,0]); return big.bit_length()
    f=pari.factor(D,10**7); sq=1
    for i in range(int(pari.matsize(f)[0])):
        q,e=int(f[i,0]),int(f[i,1])
        if q<10**7: sq*=q**(e//2)
    k=None; x=1; q=p%n
    for i in range(1,100001):
        x=x*q%n
        if x==1: k=i;break
    print('%-16s %4d %4d %4d %5s %5s %-7d %-9d %-9d %-6d %5s %5d %6s'%(lab,n%4,n%3,t%4,n>p,b<p//2,lp(tw),lp(n-1),lp(n+1),sq,k is None,abs(t).bit_length(),'even' if b%2==0 else 'odd'))
print('\nElkies primes (t^2-4p square mod l) among odd primes l<=L; low counts make 1990s SEA harder')
from sympy import primerange, legendre_symbol
for lab,p,seed in cases:
    c=expand(seed,p); r=(-27*pow(c,-1,p))%p
    b=pow(r,(p+1)//4,p) if p%4==3 else int(pari.sqrt(pari.Mod(r,p)).lift())
    E=pari.ellinit([pari.Mod(-3,p),pari.Mod(b,p)]); n=int(pari.ellcard(E)); t=p+1-n; disc=t*t-4*p
    out=[]
    for Lmax in (50,100,200):
        els=[l for l in primerange(3,Lmax+1) if legendre_symbol(disc%l,l)>=0]
        tot=len(list(primerange(3,Lmax+1))); out.append('%d/%d'%(len(els),tot))
    # product of Elkies primes up to 200 vs needed 4*sqrt(p)
    import math
    prodE=1
    for l in primerange(3,201):
        if legendre_symbol(disc%l,l)>=0: prodE*=l
    print('%-16s Elkies <=50,100,200: %s   log2(prod Elkies<=200)=%.0f  need %.0f'%(lab,' '.join(out),math.log2(prodE),math.log2(4*math.isqrt(p))))
