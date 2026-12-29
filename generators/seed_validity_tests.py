# Items 1-3: (1) seed expansion read directly as polynomial-basis b under both 163-bit pentanomials;
# (2) the seed expanded at the other NIST sizes (GNB via the audit's normal-basis rows, and raw polynomial) and at the
# prime sizes with a=-3; (3) seed +/- k for k<=2000 in GNB-163: is any neighbour a valid (2 x prime) curve?
import sys,os,csv; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common'))
import audit, cypari2
pari=cypari2.Pari(); pari.allocatemem(2**30)
SEED='85e25bfe5c86226cdb12016f7553f9d0e693a268'
def ord2(m,f,b,a=1):
    P=' + '.join('t^%d'%i for i in range(f.bit_length()) if f>>i&1)
    el=lambda v:(' + '.join('t^%d'%i for i in range(v.bit_length()) if v>>i&1)) or '0'
    return int(pari("my(g=ffgen(Mod(1,2)*(%s),'t)); my(E=ellinit([1, subst(%s,'t,g), 0, 0, subst(%s,'t,g)], g)); ellcard(E)"%(P,el(a),el(b))))
def valid2(m,f,b):
    N=ord2(m,f,b); return N%2==0 and bool(pari.isprime(N//2)), N
def valid_p(p,b):
    E=pari.ellinit([0,0,0,p-3,b],p)
    try: N=int(pari.ellcard(E))
    except Exception as e: return None,None
    return bool(pari.isprime(N)), N
fields={r['curve']:(int(r['m']),int(r['polynomial'],16)) for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common','inputs.csv')))}
print('== item 1: expansion read directly in polynomial basis')
x=audit.expand(SEED,163)
for name,f in (('FIPS pentanomial x^163+x^7+x^6+x^3+1',(1<<163)|0xC9),('X9.62 pentanomial x^163+x^8+x^2+x+1',(1<<163)|0x107)):
    v,N=valid2(163,f,x); print('  %-40s valid(2*prime)=%s'%(name,v))
# as b in normal basis then converted = the real curve (sanity)
R=audit.matrix(163,(1<<163)|0xC9); bpoly=audit.convert(x,R); v,N=valid2(163,(1<<163)|0xC9,bpoly); print('  sanity: converted normal-basis b -> valid=%s'%v)
print('== item 2: the seed at other sizes')
for c,(m,f) in fields.items():
    if m==163: continue
    x=audit.expand(SEED,m); R=audit.matrix(m,f)
    v1,_=valid2(m,f,x); v2,_=valid2(m,f,audit.convert(x,R)); print('  m=%d  raw-poly valid=%s   GNB->poly valid=%s'%(m,v1,v2))
primes={'P-192':2**192-2**64-1,'P-224':2**224-2**96+1,'P-256':2**256-2**224+2**192+2**96-1,'P-384':2**384-2**128-2**96+2**32-1,'P-521':2**521-1}
import hashlib
for n,p in primes.items():
    s=int(SEED,16); L=p.bit_length(); v=(p.bit_length()-1)//160; w=p.bit_length()-1-160*v
    h0=int.from_bytes(hashlib.sha1(s.to_bytes(20,'big')).digest(),'big')&((1<<w)-1) if w else 0
    r=h0
    for i in range(1,v+1): r=(r<<160)|int.from_bytes(hashlib.sha1(((s+i)%(1<<160)).to_bytes(20,'big')).digest(),'big')
    # X9.62: b^2 r = a^3 mod p, a=-3 -> b = sqrt(-27/r); take both roots
    if r%p==0: print('  %s r=0'%n); continue
    inv=pow(r,-1,p); c=(-27*inv)%p
    if pow(c,(p-1)//2,p)!=1: print('  %s: -27/r not a square -> seed rejected at this size'%n); continue
    b=pow(c,(p+1)//4,p) if p%4==3 else int(pari.sqrt(pari.Mod(c,p)).lift())
    res=[]
    for bb in (b,p-b):
        vv,N=valid_p(p,bb); res.append(vv)
    print('  %s: prime-order for roots %s'%(n,res))
print('== item 3: neighbours seed-k / seed+k in GNB-163, k<=2000')
f=(1<<163)|0xC9; R=audit.matrix(163,f); s0=int(SEED,16); found=[]
KMAX=int(sys.argv[1]) if len(sys.argv)>1 else 2000
for k in range(1,KMAX+1):
    for sgn in (-1,1):
        s=(s0+sgn*k)%(1<<160); x=audit.expand('%040x'%s,163); b=audit.convert(x,R)
        v,N=valid2(163,f,b)
        if v: found.append(sgn*k)
print('  valid neighbours (signed k):',found[:20],'count',len(found),'(k<=%d)'%KMAX)
