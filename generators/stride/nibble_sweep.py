# 4-bit (hex-digit) packing: 40 consecutive (or strided) outputs, one hex digit each, from the LCG family, seed-free by lattice.
import sys,os
_here=os.path.dirname(os.path.abspath(__file__))                    # stride_sweep lives here
sys.path.insert(0,os.path.dirname(_here)); sys.path.insert(0,_here)  # prefix_lattice in generators/
from prefix_lattice import solve
from stride_sweep import GENS,TARGETS,forms,stride_consts
GENS=dict(GENS); GENS.update({'minstd16807':(16807,0,(1<<31)-1),'minstd48271':(48271,0,(1<<31)-1),'bsd31':(1103515245,12345,1<<31),'randu':(65539,0,1<<31),'maple':(427419669081,0,10**12-11)})
def nibbles(b,order):
    n=[]; 
    for x in b: n+=[x>>4,x&15]
    return n if order=='hi-first' else [n[i^1] for i in range(40)]
hits=[]
# control: plant 40 top nibbles of bsd31 stride 1 from seed 0x1234567
A,C,M=GENS['bsd31']; x=0x1234567; ctl=[]
for i in range(40): x=(A*x+C)%M; ctl.append(x>>27)
r=solve(ctl,4,27,A,C,M); print('control (bsd31 top nibble, 40 outputs):', 'recovered' if r is not None else 'FAILED', hex(r) if r else '')
for tn,T in TARGETS.items():
    for fn,b in forms(T).items():
        for order in ('hi-first','lo-first'):
            nb=nibbles(b,order)
            for g,(A,C,M) in GENS.items():
                sb=M.bit_length()-1
                for k in range(1,9):
                    Ak,Ck=stride_consts(A,C,M,k)
                    for shift in sorted(set([sb-4,sb-5,sb-8,sb-12,sb-16,16,12,8,4,0])):
                        if shift<0 or shift+4>sb: continue
                        r=solve(nb,4,shift,Ak,Ck,M)
                        if r is not None: hits.append((tn,fn,order,g,k,shift,hex(r))); print('HIT',hits[-1])
print('nibble sweep done; hits:',hits)
