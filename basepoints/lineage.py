import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common'))
import json
from lib import *
hp=json.load(open('halfpoints.json'))
def valid(K,c,x):
    """x is x-coordinate of a point in the order-n subgroup"""
    P=ys(K,x,c['a'],c['b'])
    if not P: return False
    return True
def prev_valid(K,c,x,limit=400):
    for d in range(1,limit+1):
        if x-d<1: return 0,d
        if valid(K,c,x-d): return x-d,d
    return None,limit
names=['sect113r1','sect113r2','sect131r1','sect131r2','sect163k1','sect193r1','sect193r2','c2pnb163v1','c2pnb163v2','c2pnb163v3','c2tnb191v1','c2tnb191v2','c2tnb191v3','c2tnb239v1','c2tnb239v2','c2tnb239v3','sect163r1','sect163r2','c2tnb359v1']
for nm in names:
    c=grab(nm); K=F(c['f'])
    print('==',nm)
    for lab in ('half','quarter'):
        for x in hp[nm][lab]:
            x=int(x,16)
            assert valid(K,c,x)
            pv,d=prev_valid(K,c,x)
            print('   %-8s x=%x  previous valid x is %s below  -> start in (%s, x]'%(lab,x,d if pv is not None else '>400', ('x-%d'%d) if pv is not None else '?'))
