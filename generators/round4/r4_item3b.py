import sys,time; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','common')); sys.path.insert(0,HERE); import audit
from lib import grab,F,ys,add
S0=int('85e25bfe5c86226cdb12016f7553f9d0e693a268',16); f163=(1<<163)|0xC9; R=audit.matrix(163,f163)
KMAX=4096
for c in ['sect163r2','sect163r1','sect163k1','c2pnb163v1','c2pnb163v2','c2pnb163v3']:
    cv=grab(c); K=F(cv['f'])
    for basis,x in (('poly',S0),('poly<<3',S0<<3))+((('NB->poly',audit.convert(S0,R)),) if cv['f']==f163 else ()):
        Y=ys(K,x,cv['a'],cv['b'])
        if not Y: print('  %-11s x=%-9s not on curve'%(c,basis),flush=True); continue
        Pt=Y[0]; G=(cv['gx'],cv['gy']); insub=(K.tr(x)==K.tr(cv['a'])); rel=[]; Q=Pt; W=G
        for k in range(1,KMAX+1):
            if Q is not None and Q[0]==G[0]: rel.append(('kP=+-G',k))
            if W is not None and W[0]==Pt[0]: rel.append(('kG=+-P',k))
            Q=add(K,Q,Pt,cv['a']); W=add(K,W,G,cv['a'])
        print('  %-11s x=%-9s on curve (in prime subgroup: %s); relations k<=%d: %s'%(c,basis,insub,KMAX,rel),flush=True)
