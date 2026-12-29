import subprocess,re,sys
from sympy import isprime,factorint
M=163
names=['sect163k1','sect163r1','sect163r2','c2pnb163v1','c2pnb163v2','c2pnb163v3','wap-wsg-idm-ecid-wtls5']
def grab(name):
    t=subprocess.run(['openssl','ecparam','-name',name,'-param_enc','explicit','-text','-noout','-conv_form','uncompressed'],capture_output=True,text=True).stdout
    d={}
    for key in ['Polynomial','A','B','Generator (uncompressed)','Order','Cofactor','Seed']:
        m=re.search(re.escape(key)+r':\s*(.*?)(?=\n[A-Z][A-Za-z ()]*:|\Z)',t,re.S)
        if m:
            v=m.group(1)
            mm=re.match(r'\s*(\d+) \(0x',v)
            if mm: d[key]=int(mm.group(1))
            else:
                h=re.sub(r'[^0-9a-fA-F]','',v)
                d[key]=h
    return d
def mk(f):
    def mul(a,b):
        r=0
        while b:
            if b&1: r^=a
            b>>=1; a<<=1
            if a>>M: a^=f
        return r
    return mul
def tr(x,mul):
    t=0;y=x
    for _ in range(M): t^=y; y=mul(y,y)
    return t
def inv(x,mul):
    r=1;e=(1<<M)-2;b=x
    while e:
        if e&1: r=mul(r,b)
        b=mul(b,b); e>>=1
    return r
def sqrt(x,mul):
    for _ in range(M-1): x=mul(x,x)
    return x
def halftr(x,mul):   # solves z^2+z=x when Tr(x)=0, M odd
    z=0;y=x
    for i in range((M+1)//2):
        z^=y; y=mul(mul(y,y),mul(y,y)) if False else mul(y,y); y=mul(y,y)
    return z
def minpoly(beta,mul):
    pw=[];p=1
    for i in range(M+1): pw.append(p); p=mul(p,beta)
    basis={}
    for d,v in enumerate(pw):
        combo=1<<d
        while v:
            h=v.bit_length()-1
            if h in basis: bv,bc=basis[h]; v^=bv; combo^=bc
            else: basis[h]=(v,combo); break
        if v==0: return combo
q=1<<M
rows=[]
for nm in names:
    d=grab(nm)
    f=int(d['Polynomial'],16); mul=mk(f)
    a=int(d['A'],16) if isinstance(d['A'],str) else d['A']
    b=int(d['B'],16) if isinstance(d['B'],str) else d['B']
    g=d['Generator (uncompressed)']; g=g[2:]; L=len(g)//2
    gx=int(g[:L],16); gy=int(g[L:],16)
    n=int(d['Order'],16) if isinstance(d['Order'],str) else d['Order']
    h=d['Cofactor'] if isinstance(d['Cofactor'],int) else int(d['Cofactor'],16)
    N=n*h; t=q+1-N
    # on curve
    on = mul(gy,gy)^mul(gx,gy) == mul(mul(gx,gx),gx)^mul(a,mul(gx,gx))^b
    # twist
    Nt=q+1+t
    ft=factorint(Nt,limit=10**6)
    big=max(ft); tw=' * '.join((str(p) if p<10**7 else f'[{p.bit_length()}-bit {"prime" if isprime(p) else "composite"}]')+(f'^{e}' if e>1 else '') for p,e in sorted(ft.items()))
    # embedding degree up to 20000
    k=None;x=1;qq=q%n
    for i in range(1,20001):
        x=x*qq%n
        if x==1: k=i;break
    # CM disc small square factors
    D=4*q-t*t
    fd=factorint(D,limit=10**6)
    sqpart=1
    for p,e in fd.items():
        if p<10**7: sqpart*=p**(e//2)
    # half point of G
    u,v=gx,gy
    lam=None;hx=[]
    c=u^a
    if tr(c,mul)==0:
        l0=halftr(c,mul)
        assert mul(l0,l0)^l0==c
        for l in (l0,l0^1):
            xp=sqrt(v^mul(u,l^1),mul)
            hx.append(xp)
    wt=lambda z:bin(z).count('1')
    rows.append(dict(name=nm,poly=hex(f),a=a,tra=tr(a,mul),b=b,trb=tr(b,mul),h=h,n=n,nprime=isprime(n),t=t,on=on,twist=tw,k=k,D=D,sq=sqpart,trgx=tr(gx,mul),gx=gx,gy=gy,hx=hx,seed=d.get('Seed'),wtb=wt(b),wta=wt(a),mp=minpoly(b,mul),mpa=minpoly(a,mul)))
for r in rows:
    print('==',r['name'],'poly',r['poly'])
    print('  seed',r['seed'])
    print('  a = %x  (bits %d, weight %d, Tr %d)'%(r['a'],r['a'].bit_length(),r['wta'],r['tra']))
    print('  b weight %d  Tr(b) %d  bits %d'%(r['wtb'],r['trb'],r['b'].bit_length()))
    print('  cofactor',r['h'],' n prime',r['nprime'],' n bits',r['n'].bit_length(),' G on curve',r['on'])
    print('  trace t = %d (bits %d) t mod 8 = %d'%(r['t'],abs(r['t']).bit_length(),r['t']%8))
    print('  twist order =',r['twist'])
    print('  embedding degree <=20000:',r['k'])
    print('  CM disc 4q-t^2: square part from primes<1e6 =',r['sq'],' D mod 8 =',r['D']%8)
    print('  Tr(Gx)=%d  Gx bits %d Gy bits %d'%(r['trgx'],r['gx'].bit_length(),r['gy'].bit_length()))
    print('  half-point x bits:',[x.bit_length() for x in r['hx']],[ '%x'%x for x in r['hx']])
print('\nshared traces (isogenous):')
import itertools
for x,y in itertools.combinations(rows,2):
    if abs(x['t'])==abs(y['t']): print('  ',x['name'],y['name'],'same |t|', 'same sign' if x['t']==y['t'] else 'opposite (twists)')
    if x['mp']==y['mp'] and x['poly']==y['poly']: print('  ',x['name'],y['name'],'b conjugate (same poly)')
print('\npairwise gcds of n, t and differences:')
from math import gcd
for x,y in itertools.combinations(rows,2):
    g=gcd(x['t'],y['t']); dn=abs(x['n']-y['n'])
    print('  %-12s %-12s gcd(t)=%d  |n1-n2| bits=%d'%(x['name'][:12],y['name'][:12],g,dn.bit_length()))
