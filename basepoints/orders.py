import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common'))
import itertools
from math import gcd
from sympy import factorint,isprime
from lib import grab
names=[l.strip() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common','bincurves.txt')) if l.strip()]
C={}
for nm in names:
    c=grab(nm); q=1<<c['M']; N=c['n']*c['h']; t=q+1-N
    C[nm]=dict(M=c['M'],n=c['n'],h=c['h'],t=t,tw=q+1+t,D=4*q-t*t,f=c['f'],a=c['a'],b=c['b'])
# identical curves (copies) -> collapse
groups={}
for nm,c in C.items(): groups.setdefault((c['f'],c['a'],c['b']),[]).append(nm)
reps={v[0]:v for v in groups.values()}
print('distinct curves:',len(reps),' copies:',[v for v in reps.values() if len(v)>1])
def fmt(x):
    f=factorint(x,limit=2*10**5); parts=[]
    for p,e in sorted(f.items()):
        s=str(p) if p<10**6 else '[%d-bit %s]'%(p.bit_length(),'prime' if isprime(p) else 'composite')
        parts.append(s+('^%d'%e if e>1 else ''))
    return ' * '.join(parts)
print('\n%-12s %4s %2s %-40s %-40s %s'%('curve','M','h','twist order','D=4q-t^2 (square part)','n-1 / n+1 small factors'))
for nm in reps:
    c=C[nm]
    f=factorint(c['D'],limit=2*10**5); sq=1
    for p,e in f.items():
        if p<10**6 and e>1: sq*=p**(e//2)
    print('%-12s %4d %2d %-40s sq=%-8s %s | %s'%(nm,c['M'],c['h'],fmt(c['tw'])[:40],sq,fmt(c['n']-1)[:60],fmt(c['n']+1)[:60]))
print('\npairwise gcds > 1000 among twist orders, n-1, n+1, D across distinct curves:')
items=[]
for nm in reps:
    c=C[nm]
    for lab,v in (('tw',c['tw']),('n-1',c['n']-1),('n+1',c['n']+1),('D',c['D']),('t',abs(c['t']))):
        items.append((nm,lab,v))
hits=0
for (n1,l1,v1),(n2,l2,v2) in itertools.combinations(items,2):
    if n1==n2: continue
    g=gcd(v1,v2)
    if g>1000:
        hits+=1; print('  %-12s %-4s %-12s %-4s gcd=%d (%d bits)'%(n1,l1,n2,l2,g,g.bit_length()))
print('hits:',hits)
# twist-shared: twist order of one equals group order of another in same field?
print('\nsame field, traces t1 = -t2 (quadratic twists of each other) or t1 = t2 (isogenous):')
for a,b in itertools.combinations(reps,2):
    if C[a]['f']==C[b]['f'] or C[a]['M']==C[b]['M']:
        if C[a]['t']==C[b]['t']: print('  isogenous:',a,b)
        if C[a]['t']==-C[b]['t']: print('  twists:',a,b)
