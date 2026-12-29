import sys,os,csv,hashlib; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','common')); sys.path.insert(0,HERE)
import audit,cypari2
pari=cypari2.Pari(); pari.allocatemem(2**30)
SEED='85e25bfe5c86226cdb12016f7553f9d0e693a268'; S0=int(SEED,16)
def valid2(m,f,b):
    P=' + '.join('t^%d'%i for i in range(f.bit_length()) if f>>i&1); el=lambda v:(' + '.join('t^%d'%i for i in range(v.bit_length()) if v>>i&1)) or '0'
    N=int(pari("my(g=ffgen(Mod(1,2)*(%s),'t)); ellcard(ellinit([1, 1, 0, 0, subst(%s,'t,g)], g))"%(P,el(b)))); return N%2==0 and bool(pari.isprime(N//2))
fields={r['curve']:(int(r['m']),int(r['polynomial'],16),r) for r in csv.DictReader(open(os.path.join(HERE,'..','..','common','inputs.csv')))}
# ---- item 9: stride-d increment models, from the +-2000 neighbour validity (recomputed for k<=400 here, both signs)
f163=(1<<163)|0xC9; R163=audit.matrix(163,f163)
val={}
for k in range(-400,401):
    s=(S0+k)%(1<<160); val[k]=valid2(163,f163,audit.convert(audit.expand('%040x'%s,163),R163))
below=[k for k in range(-400,0) if val[k]]; above=[k for k in range(1,401) if val[k]]
print('item 9: acceptable neighbours within -400..400:',below,above)
for d in (1,2,3,4,5,8,16,32,64,100,128,256):
    # ascending generator with stride d reaches S0 from start S0-j*d (j>=1) iff no acceptable seed at S0-i*d for 1<=i<j
    blocked=[k for k in below if (-k)%d==0]
    window=(-max(blocked) if blocked else None)
    print('  stride %3d: nearest acceptable at S0-%s -> start window length %s'%(d,(-max(blocked) if blocked else '>400'),(window if window else '>400')))
# ---- item 7: sibling seeds read naively in polynomial basis, and sibling seeds at 163 bits
print('item 7:')
for c,(m,f,r) in fields.items():
    sd=r['seed'] if 'seed' in r else None
    if not sd:
        import subprocess,re
        t=subprocess.run(['openssl','ecparam','-name',c,'-param_enc','explicit','-text','-noout'],capture_output=True,text=True).stdout
        sd=re.search(r'Seed:\s*((?:[0-9a-f]{2}:?\s*)+)',t).group(1).replace(':','').replace(' ','').replace('\n','')
    x=audit.expand(sd,m); naive=valid2(m,f,x)
    at163=valid2(163,f163,audit.convert(audit.expand(sd,163),R163)) if m!=163 else '-'
    print('  %-6s naive-poly valid=%s   this seed at 163 (GNB) valid=%s'%(c,naive,at163))
# ---- item 1: which NB convention makes expansion(seed)==b_NB for each curve: cyclic shifts and bit reversal of the coordinate vector
print('item 1: conventions under which expansion(seed) converts to the published b')
import subprocess,re
for c,(m,f,r) in fields.items():
    sd=r['seed']; b=int(r['b'],16)
    x=audit.expand(sd,m); R=audit.matrix(m,f); hits=[]
    bits=bin(x)[2:].zfill(m)
    for rev in (False,True):
        bb=bits[::-1] if rev else bits
        for s in range(m):
            v=int(bb[s:]+bb[:s],2)
            if audit.convert(v,R)==b: hits.append(('rev' if rev else 'fwd',s))
    print('  %-6s %s'%(c,hits))
