import subprocess,re
def grab(name):
    t=subprocess.run(['openssl','ecparam','-name',name,'-param_enc','explicit','-text','-noout','-conv_form','uncompressed'],capture_output=True,text=True).stdout
    d={}
    for key in ['Polynomial','A','B','Generator (uncompressed)','Order','Cofactor','Seed']:
        m=re.search(re.escape(key)+r':\s*(.*?)(?=\n[A-Z][A-Za-z ()]*:|\Z)',t,re.S)
        if not m: continue
        v=m.group(1); mm=re.match(r'\s*(\d+) \(0x',v)
        d[key]=int(mm.group(1)) if mm else re.sub(r'[^0-9a-fA-F]','',v)
    f=int(d['Polynomial'],16); M=f.bit_length()-1
    a=int(d['A'],16) if isinstance(d['A'],str) else d['A']; b=int(d['B'],16) if isinstance(d['B'],str) else d['B']
    g=d['Generator (uncompressed)'][2:]; L=len(g)//2; gx=int(g[:L],16); gy=int(g[L:],16)
    n=int(d['Order'],16) if isinstance(d['Order'],str) else d['Order']; h=d['Cofactor']
    return dict(name=name,M=M,f=f,a=a,b=b,gx=gx,gy=gy,n=n,h=h,seed=d.get('Seed'))
class F:
    def __init__(s,f):
        s.f=f; s.M=f.bit_length()-1
    def mul(s,a,b):
        r=0;M=s.M;f=s.f
        while b:
            if b&1: r^=a
            b>>=1; a<<=1
            if a>>M: a^=f
        return r
    def sq(s,a): return s.mul(a,a)
    def tr(s,x):
        t=0;y=x
        for _ in range(s.M): t^=y; y=s.sq(y)
        return t
    def inv(s,x):
        r=1;e=(1<<s.M)-2;b=x
        while e:
            if e&1: r=s.mul(r,b)
            b=s.sq(b); e>>=1
        return r
    def sqrt(s,x):
        for _ in range(s.M-1): x=s.sq(x)
        return x
    def halftr(s,x):
        z=0;y=x
        for i in range((s.M+1)//2):
            z^=y; y=s.sq(s.sq(y))
        return z
    def solve_quad(s,c):   # z^2+z=c, needs Tr(c)=0, M odd
        z=s.halftr(c)
        return z if s.sq(z)^z==c else None
def dbl(K,x,y,a):
    l=x^K.mul(y,K.inv(x)); x3=K.mul(l,l)^l^a; y3=K.mul(x,x)^K.mul(l^1,x3); return x3,y3
def add(K,P,Q,a):
    if P is None: return Q
    if Q is None: return P
    x1,y1=P;x2,y2=Q
    if x1==x2:
        if y1==y2: return dbl(K,x1,y1,a)
        return None
    l=K.mul(y1^y2,K.inv(x1^x2)); x3=K.mul(l,l)^l^x1^x2^a; y3=K.mul(l,x1^x3)^x3^y1; return x3,y3
def smul(K,k,P,a):
    R=None
    for bit in bin(k)[2:]:
        if R: R=dbl(K,R[0],R[1],a)
        if bit=='1': R=add(K,R,P,a)
    return R
def halves(K,x,y,a):
    """all points Q with 2Q=(x,y)"""
    c=x^a
    if K.M%2==0: return []
    l0=K.solve_quad(c)
    if l0 is None: return []
    out=[]
    for l in (l0,l0^1):
        xp=K.sqrt(y^K.mul(x,l^1)); yp=K.mul(xp,l^xp)
        assert dbl(K,xp,yp,a)==(x,y)
        out.append((xp,yp))
    return out
def ys(K,x,a,b):
    """points with this x"""
    if x==0: return [(0,K.sqrt(b))]
    c=x^a^K.mul(b,K.inv(K.sq(x)))
    z=K.solve_quad(c)
    if z is None: return []
    return [(x,K.mul(x,z)),(x,K.mul(x,z^1))]
