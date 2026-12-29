import subprocess,re,itertools
from sympy import isprime,factorint
from math import gcd
def grab(name):
    t=subprocess.run(['openssl','ecparam','-name',name,'-param_enc','explicit','-text','-noout','-conv_form','uncompressed'],capture_output=True,text=True).stdout
    d={}
    for key in ['Polynomial','A','B','Generator (uncompressed)','Order','Cofactor']:
        m=re.search(re.escape(key)+r':\s*(.*?)(?=\n[A-Z][A-Za-z ()]*:|\Z)',t,re.S)
        v=m.group(1); mm=re.match(r'\s*(\d+) \(0x',v)
        d[key]=int(mm.group(1)) if mm else re.sub(r'[^0-9a-fA-F]','',v)
    return d
def mk(f,M):
    def mul(a,b):
        r=0
        while b:
            if b&1: r^=a
            b>>=1; a<<=1
            if a>>M: a^=f
        return r
    return mul
def tr(x,mul,M):
    t=0;y=x
    for _ in range(M): t^=y; y=mul(y,y)
    return t
def inv(x,mul,M):
    r=1;e=(1<<M)-2;b=x
    while e:
        if e&1: r=mul(r,b)
        b=mul(b,b); e>>=1
    return r
def sqrt(x,mul,M):
    for _ in range(M-1): x=mul(x,x)
    return x
def halftr(x,mul,M):
    z=0;y=x
    for i in range((M+1)//2):
        z^=y; y=mul(y,y); y=mul(y,y)
    return z
def dbl(x,y,a,mul,M):
    l=x^mul(y,inv(x,mul,M)); x3=mul(l,l)^l^a; y3=mul(x,x)^mul(l^1,x3); return x3,y3
names=[('K',163),('B',163),('K',233),('B',233),('K',283),('B',283),('K',409),('B',409),('K',571),('B',571)]
oss={('K',163):'sect163k1',('B',163):'sect163r2',('K',233):'sect233k1',('B',233):'sect233r1',('K',283):'sect283k1',('B',283):'sect283r1',('K',409):'sect409k1',('B',409):'sect409r1',('K',571):'sect571k1',('B',571):'sect571r1'}
rows=[]
for key in names:
    nm=oss[key]; M=key[1]; d=grab(nm); f=int(d['Polynomial'],16); mul=mk(f,M)
    a=int(d['A'],16) if isinstance(d['A'],str) else d['A']; b=int(d['B'],16) if isinstance(d['B'],str) else d['B']
    g=d['Generator (uncompressed)'][2:]; L=len(g)//2; gx=int(g[:L],16); gy=int(g[L:],16)
    n=int(d['Order'],16) if isinstance(d['Order'],str) else d['Order']; h=d['Cofactor']
    q=1<<M; t=q+1-n*h; Nt=q+1+t
    ft=factorint(Nt,limit=10**5); big=max(ft); 
    tw='largest factor %d bits%s'%(big.bit_length(),' (prime)' if isprime(big) else ' (composite)')
    D=4*q-t*t; fd=factorint(D,limit=10**5); sq=1
    for p,e in fd.items():
        if p<10**6: sq*=p**(e//2)
    k=None;x=1;qq=q%n
    for i in range(1,5001):
        x=x*qq%n
        if x==1: k=i;break
    c=gx^a; hx=[]
    if tr(c,mul,M)==0:
        l0=halftr(c,mul,M); assert mul(l0,l0)^l0==c
        for l in (l0,l0^1):
            xp=sqrt(gy^mul(gx,l^1),mul,M); yp=mul(xp,l^xp); assert dbl(xp,yp,a,mul,M)==(gx,gy); hx.append(xp)
    wt=lambda z:bin(z).count('1')
    rows.append(dict(name='%s-%d'%key,M=M,h=h,t=t,tw=tw,sq=sq,k=k,wtb=wt(b),trb=tr(b,mul,M),bbits=b.bit_length(),gx=gx,gy=gy,gxb=gx.bit_length(),gyb=gy.bit_length(),trgx=tr(gx,mul,M),hx=[x.bit_length() for x in hx],tmod=t%8,Dmod=D%8,n=n))
print('%-6s %2s %5s %6s %5s %4s %-32s %5s %4s %5s %-8s'%('curve','h','t%8','|t|bit','sqD','k','twist','wt(b)','Trb','TrGx','halfpt bits'))
for r in rows:
    print('%-6s %2d %5d %6d %5d %4s %-32s %5s %4d %5d %s'%(r['name'],r['h'],r['tmod'],abs(r['t']).bit_length(),r['sq'],r['k'],r['tw'],('%d/%d'%(r['wtb'],r['M'])) if r['name'][0]=='B' else '-',r['trb'],r['trgx'],r['hx']))
print('\nB-curves: b weight as fraction of M:',[(r['name'],round(r['wtb']/r['M'],3)) for r in rows if r['name'][0]=='B'])
print('Gx/Gy bit lengths:',[(r['name'],r['gxb'],r['gyb']) for r in rows])
