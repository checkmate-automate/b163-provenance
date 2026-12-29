# Is B-163's generator (or either cofactor-2 preimage) the first usable x at or above a natural start value,
# in polynomial or normal basis?  Certicom's generators carry this mark; B-163's does not.
import sys,os,hashlib; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common'))
import audit
from lib import *
c=grab('sect163r2'); K=F(c['f']); M=163; R=audit.matrix(M,c['f']); inv=audit.inverse(R)
seed=int(c['Seed'],16) if 'Seed' in c else 0x85e25bfe5c86226cdb12016f7553f9d0e693a268
hv=halves(K,c['gx'],c['gy'],c['a'])
def valid(x,sub):
    if not ys(K,x,c['a'],c['b']): return False
    return (K.tr(x)==1) if sub else True
targets={'Gx poly':c['gx'],'Gx normal':inv(c['gx']),'half0 poly':hv[0][0],'half1 poly':hv[1][0],'half0 normal':inv(hv[0][0]),'half1 normal':inv(hv[1][0])}
starts={'0':0,'seed':seed,'seed<<3':seed<<3,'b poly':c['b'],'b normal':inv(c['b']),'sha1(seed)':int.from_bytes(hashlib.sha1(seed.to_bytes(20,'big')).digest(),'big'),'expansion(seed)':audit.expand('%040x'%seed,M)}
for tn,x in targets.items():
    for sn,s in starts.items():
        d=x-s
        if 0<=d<=20000:
            for sub in (False,True): print(tn,sn,d,'first',('subgroup' if sub else 'any'),all(not valid(z,sub) for z in range(s,x)))
        else: print('%-14s start %-16s distance %s'%(tn,sn,'neg' if d<0 else '2^%d'%d.bit_length()))
for tn,x in targets.items():
    for sub in (False,True):
        g=1
        while not valid(x-g,sub): g+=1
        print('%-14s previous usable (%s) at x-%d'%(tn,'subgroup' if sub else 'any',g))
