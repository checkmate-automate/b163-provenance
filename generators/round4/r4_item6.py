# Item 6: the seed expanded at the classic ONB sizes. Build a type-1 or type-2 optimal normal basis for each m with PARI,
# read the X9.62 expansion as normal-basis coordinates, convert to the polynomial basis {1,beta,...,beta^(m-1)} with
# modulus minpoly(beta), and count points on y^2+xy=x^3+x^2+b. Also the naive polynomial reading under that modulus.
import sys,os,cypari2; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','common')); sys.path.insert(0,HERE); import audit
pari=cypari2.Pari(); pari.allocatemem(2**30)
SEED='85e25bfe5c86226cdb12016f7553f9d0e693a268'
def onb_type(m):
    if pari.isprime(m+1) and pari.znorder(pari.Mod(2,m+1))==m: return 1
    q=2*m+1
    if pari.isprime(q):
        o=int(pari.znorder(pari.Mod(2,q)))
        if o==2*m or (q%4==3 and o==m): return 2
    return 0
def build(m,T):
    # beta: T=1: primitive (m+1)-th root of unity in GF(2^m); T=2: gamma+gamma^-1 with gamma primitive (2m+1)-th root in GF(2^(2m))
    if T==1:
        pari("w=ffgen(ffinit(2,%d),'w);"%m); pari("beta=ffprimroot(w)^((2^%d-1)/%d);"%(m,m+1)); deg=m
    else:
        pari("w=ffgen(ffinit(2,%d),'w);"%(2*m)); pari("gam=ffprimroot(w)^((2^%d-1)/%d); beta=gam+1/gam;"%(2*m,2*m+1)); deg=2*m
    pari("mp=minpoly(beta,'x); cv(x,d)=my(p=lift(lift(x.pol))); vectorv(d,i,polcoef(p,i-1));")
    mp=int(''.join(str(int(pari("lift(polcoef(mp,%d))"%i))%2) for i in range(m,-1,-1)),2)
    pari("M=matrix(%d,%d,i,j,0); for(j=1,%d, M[,j]=cv(beta^(j-1),%d)); M=M*Mod(1,2);"%(deg,m,m,deg))
    conv=[]
    for i in range(m):
        c=pari("my(t=cv(beta^(2^%d),%d)*Mod(1,2)); my(s=matinverseimage(M,t)); if(s==[]~,-1,vector(%d,j,lift(s[j])))"%(i,deg,m))
        assert str(c)!='-1', 'no solution'
        conv.append(sum(int(c[j])<<j for j in range(m)))
    def nb_to_poly(x):  # x: m-bit int, bit (m-1-i) is coefficient of beta^(2^i) (same convention as audit.convert)
        out=0
        for i in range(m):
            if (x>>(m-1-i))&1: out^=conv[i]
        return out
    return mp,nb_to_poly
def valid(m,mp,b):
    P=' + '.join('t^%d'%i for i in range(mp.bit_length()) if mp>>i&1); el=lambda v:(' + '.join('t^%d'%i for i in range(v.bit_length()) if v>>i&1)) or '0'
    N=int(pari("my(g=ffgen(Mod(1,2)*(%s),'t)); ellcard(ellinit([1,1,0,0,subst(%s,'t,g)],g))"%(P,el(b)))); return N%2==0 and bool(pari.isprime(N//2))
for m in (155,162,173,179,185,191,194,196,209,210,230,233):
    T=onb_type(m)
    if not T: print('m=%d: no ONB'%m); continue
    try:
        mp,cvt=build(m,T)
    except Exception as e: print('m=%d type %d: build failed: %s'%(m,T,str(e)[:60])); continue
    x=audit.expand(SEED,m)
    print('m=%d ONB type %d: NB-read valid=%s   naive-poly valid=%s'%(m,T,valid(m,mp,cvt(x)),valid(m,mp,x)),flush=True)
# control: B-233 (type-2 ONB exists for 233) must validate under NB reading
mp,cvt=build(233,2); x=audit.expand('74D59FF07F6B413D0EA14B344B20A2DB049B50C3'.lower(),233); print('control B-233 under constructed type-2 ONB: valid=%s'%valid(233,mp,cvt(x)))
