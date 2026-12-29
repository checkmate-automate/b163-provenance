# Reads <session>.jsonl files, builds the neutral population of valid curves, and compares every order-dependent property
# of the four rejected candidates (P-224 #777 #1485 #5736, P-256 #876) and the accepted ones against population base rates.
import json,glob,sys,math
from sympy import primerange, legendre_symbol, factorint, isprime
P={'p192':(1<<192)-(1<<64)-1,'p224':(1<<224)-(1<<96)+1,'p256':(1<<256)-(1<<224)+(1<<192)+(1<<96)-1,'p384':(1<<384)-(1<<128)-(1<<96)+(1<<32)-1,'p521':(1<<521)-1}
ACC={('p192',139),('p224',7026),('p256',1842),('p384',2688),('p521',1136)}; REJ={('p224',777),('p224',1485),('p224',5736),('p256',876)}
L=list(primerange(3,100))
def feats(p,n,sec):
    t=p+1-n; d=t*t-4*p; tw=2*p+2-n
    f={'n<p':n<p,'n_bits<=L':n.bit_length()<=p.bit_length(),'t%3':t%3,'t%5':t%5,'t%7':t%7,'t%8':t%8,'n%3':n%3,'n%4':n%4}
    ea=[legendre_symbol(d%l,l)>=0 for l in L]; f['elkies<100']=sum(ea); f['elkies<30']=sum(ea[:9])
    for l,e in zip(L[:6],ea): f['E%d'%l]=e
    f['twist_lp_bits']=max(factorint(tw,limit=10**6)).bit_length(); f['n-1_lp_bits']=max(factorint(n-1,limit=10**6)).bit_length()
    f['sea_sec_bucket']=int(math.log2(sec+1)) if sec else None
    return f
pop=[];sp=[]
for fn in glob.glob('*.jsonl'):
    name=fn[:-6]; p=P[name]
    for line in open(fn):
        r=json.loads(line)
        if r.get('status')!='counted': continue
        for lab,v in r['roots'].items():
            if v['status']!='prime': continue
            f=feats(p,int(v['n']),v.get('sec',0)); f.update(session=name,k=r['k'],root=lab)
            key=(name,r['k']); f['role']='ACC' if key in ACC else ('REJ' if key in REJ else 'pop'); (sp if f['role']!='pop' else pop).append(f)
print('population valid curves:',len(pop),' special:',len(sp))
rej=[s for s in sp if s['role']=='REJ']; acc=[s for s in sp if s['role']=='ACC']
for kk in [k for k in (pop[0] if pop else rej[0]) if k not in ('session','k','root','role')]:
    rv=[s[kk] for s in rej]; av=[s[kk] for s in acc]; base=sum(1 for s in pop if s[kk] in set(rv))/len(pop) if pop else float('nan')
    print('%-14s rej=%-28s acc=%-34s P(pop in reject set)=%.3f%s'%(kk,rv,av,base,'  <== separates' if set(rv).isdisjoint(av) else ''))
