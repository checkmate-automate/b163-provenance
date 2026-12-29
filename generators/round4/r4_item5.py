# Item 5: the withdrawn June K-163 point: half-points, scan origin, bit lengths, small-multiple relation to the July (Certicom) point, both bases
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','common')); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..')); 
import audit; from lib import grab,F,ys,halves,add
from prefix_lattice import solve
A,C,M=0x5DEECE66D,0xB,1<<48
cv=grab('sect163k1'); K=F(cv['f']); R=audit.matrix(163,cv['f']); inv=audit.inverse(R)
jx_nb=0x7fde7c49855ceb00dbd1a01031b46ea59572fa7c2; jy_nb=0x3cc314ada05d68f5bc68a03fa2a51532676976740
jx=audit.convert(jx_nb,R); jy=audit.convert(jy_nb,R)
Y=ys(K,jx,cv['a'],cv['b']); print('June point on K-163 (poly):', (jx,jy) in Y)
J=(jx,jy); G=(cv['gx'],cv['gy'])
def fp(name,v):
    bs=v.to_bytes(21,'big'); ws=[int.from_bytes(bs[i:i+4],'big') for i in range(1,21,4)]
    print('  %-26s bits=%3d topbits=%s lat31=%s lat8=%s'%(name,v.bit_length(),''.join(str(w>>31) for w in ws),solve([w&0x7fffffff for w in ws],31,17,A,C,M) is not None if all(w>>31==0 for w in ws) else False, solve(list(bs[1:17]),8,40,A,C,M) is not None))
print('bit lengths / fingerprints:'); fp('June Gx poly',jx); fp('June Gy poly',jy); fp('June Gx normal',jx_nb); fp('June Gy normal',jy_nb)
print('half-points of the June point:')
for h in halves(K,jx,jy,cv['a']):
    fp('half x poly',h[0]); fp('half x normal',inv(h[0]))
    for q in halves(K,h[0],h[1],cv['a']): fp('quarter x poly',q[0]); fp('quarter x normal',inv(q[0]))
print('scan origin: previous usable x below each coordinate (any point / subgroup):')
def valid(x,sub):
    if not ys(K,x,cv['a'],cv['b']): return False
    return (K.tr(x)==K.tr(cv['a'])) if sub else True
for name,x in (('June Gx poly',jx),('June Gx normal',jx_nb)):
    for sub in (False,True):
        g=1
        while not valid(x-g,sub): g+=1
        print('  %-16s %-8s previous usable at x-%d'%(name,'subgroup' if sub else 'any',g))
print('small-multiple relation between June point and July (Certicom) point, k<=2^14:')
rel=[]; Q=J; W=G
for k in range(1,2**14+1):
    if Q[0]==G[0]: rel.append(('kJ=+-G',k))
    if W[0]==J[0]: rel.append(('kG=+-J',k))
    Q=add(K,Q,J,cv['a']); W=add(K,W,G,cv['a'])
print('  ',rel)
