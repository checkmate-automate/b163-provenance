# Builds targets.txt: Gx, Gy and the coordinates of the cofactor preimages (half-points; quarter-points for h=4) of the ten NIST binary curves,
# in polynomial basis and in the FIPS 186 normal basis (common/audit.py matrices).
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','common')); import audit; from lib import grab,F,halves
rows=[]; NB={}
for c in ['sect163r2','sect233r1','sect283r1','sect409r1','sect571r1','sect163k1','sect233k1','sect283k1','sect409k1','sect571k1']:
    cv=grab(c); m=cv['M']; f=cv['f']; K=F(f)
    if m not in NB: R=audit.matrix(m,f); NB[m]=(R,audit.inverse(R))
    R,inv=NB[m]; vals=[('Gx',cv['gx']),('Gy',cv['gy'])]
    H=halves(K,cv['gx'],cv['gy'],cv['a'])
    for i,(hx,hy) in enumerate(H): vals+=[('H%dx'%i,hx),('H%dy'%i,hy)]
    if cv['h']==4:
        for i,(hx,hy) in enumerate(H):
            for j,(qx,qy) in enumerate(halves(K,hx,hy,cv['a'])): vals+=[('Q%d%dx'%(i,j),qx),('Q%d%dy'%(i,j),qy)]
    for tag,v in vals:
        nb=inv(v); assert audit.convert(nb,R)==v
        rows.append('%s %s poly %x'%(c,tag,v)); rows.append('%s %s nb %x'%(c,tag,nb))
open(os.path.join(HERE,'targets.txt'),'w').write('\n'.join(rows)+'\n'); print(len(rows),'targets')
