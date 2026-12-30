import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modelB import *
for kind,how in (('bsd','half_hi'),('bsd','half_lo'),('bsd','v7'),('bsd','word')):
    for order in ('MS','LS'):
        for W in (32,64):
            r,_=solve(kind,how,B163,order,W,240); print(f'B-163 {kind:8s} {how:8s} {order} W={W}: {r}'); sys.stdout.flush()
            if r.startswith('unrepresentable'): break
