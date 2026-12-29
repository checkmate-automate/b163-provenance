import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common'))
import csv,json,sys
from lib import *
names=[l.strip() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common','bincurves.txt')) if l.strip()]
out={}
for nm in names:
    c=grab(nm); K=F(c['f'])
    if K.M%2==0: print(nm,'even degree, skip'); continue
    H=halves(K,c['gx'],c['gy'],c['a'])
    Q=[]
    for (x,y) in H: Q+=halves(K,x,y,c['a'])
    out[nm]=dict(M=K.M,gx=c['gx'],gy=c['gy'],half=[p[0] for p in H],quarter=[p[0] for p in Q],seed=c['seed'])
    print('%-24s M=%3d half x bits %s quarter x bits %s'%(nm,K.M,[p[0].bit_length() for p in H],[p[0].bit_length() for p in Q]),flush=True)
json.dump({k:{kk:(vv if not isinstance(vv,int) else hex(vv)) if not isinstance(vv,list) else [hex(x) for x in vv] for kk,vv in v.items()} for k,v in out.items()},open('halfpoints.json','w'),indent=1)
