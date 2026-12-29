import csv, datetime, sys
pass
import lcgscan as L
import os; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common')
seeds={}
for r in csv.DictReader(open(D+'/seeds.csv')): seeds[r['id']]=r['seed'].lower()
for k,v in L.SEEDS.items(): seeds['NIST '+k]=v.lower()
a,c,B=L.GENS['drand48']; M=1<<48; ainv=pow(a,-1,M)
rows=[]; seen={}
for name,hx in seeds.items():
    if len(hx)!=40: continue
    sb=bytes.fromhex(hx)
    for kind,S,w,j,per in (('prime-style (1 byte per output)',8,8,40,20),('binary-style (31-bit word per output)',32,31,17,5)):
        ys=L.chunks(sb,S,(0,0)); r=L.solve(ys,w,j,a,c,B)
        if r is None or r=='UNDERDETERMINED': continue
        x=r
        for k in range(0,3_000_000):
            if x&0xFFFF==0x330E and (k-1)%per==0:
                t=x>>16
                if 852000000<=t<=930000000: rows.append((t,t,name,kind,(k-1)//per+1,'clock')); break
                if 426000000<=t<=465000000: rows.append((2*t,t,name,kind,(k-1)//per+1,'halved clock')); break
            x=((x-c)*ainv)%M
        else: rows.append((0,0,name,kind,None,'state found, no start within 3M steps'))
rows.sort()
prev=None
for T,t,name,kind,cand,how in rows:
    if hx in seen: pass
    d=datetime.datetime.fromtimestamp(T,datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S') if T else '-'
    gap='' if prev is None or not T else '  (+%s)'%str(datetime.timedelta(seconds=T-prev))
    print('%-22s %s%s  seed value %d [%s]  candidate #%s  %s'%(name,d,gap,t,how,cand,kind))
    if T: prev=T
