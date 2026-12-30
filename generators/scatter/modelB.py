# Model B: known generator, unknown seed, bounded in-order selection of outputs (scattered draws) feeding the target chunks.
import sys,time,random
from z3 import *
B163=bytes.fromhex('85E25BFE5C86226CDB12016F7553F9D0E693A268')
KEA_RA=bytes.fromhex('6201dd56237c228a3f54bc7e794bdf3241c67ea6')
def gen_states(kind,W):
    if kind=='bsd':          # 31-bit state, x <- (1103515245 x + 12345) mod 2^31 ; output = full state
        s0=BitVec('s0',31); st=[s0]; M=(1<<31)-1; A,C=1,0
        for i in range(W):
            A=(A*1103515245)&M; C=(C*1103515245+12345)&M
            st.append(BitVecVal(A,31)*s0+BitVecVal(C,31))
        return s0,st
    if kind=='lrand48':      # 48-bit state, x <- (0x5DEECE66D x + 0xB) mod 2^48
        s0=BitVec('s0',48); st=[s0]; M=(1<<48)-1; A,C=1,0
        for i in range(W):
            A=(A*0x5DEECE66D)&M; C=(C*0x5DEECE66D+0xB)&M   # closed form: s_i = A s0 + C, shallow circuit
            st.append(BitVecVal(A,48)*s0+BitVecVal(C,48))
        return s0,st
def chunk(kind,s,how):
    if kind=='bsd':
        return {'word':s,'byte_hi':Extract(30,23,s),'byte_lo':Extract(7,0,s),'half_hi':Extract(30,15,s),'half_lo':Extract(15,0,s),'v7':Extract(30,16,s)}[how]
    if kind=='lrand48':
        return {'byte_hi':Extract(47,40,s),'half_hi':Extract(47,32,s),'mrand':Extract(47,16,s),'lrand':Extract(47,17,s),'byte_lo':Extract(24,17,s)}[how]
def targets(data,how,order):
    n={'word':4,'mrand':4,'lrand':4,'byte_hi':1,'byte_lo':1,'half_hi':2,'half_lo':2,'v7':2}[how]
    ch=[data[i:i+n] for i in range(0,20,n)]
    if order=='LS': ch=ch[::-1]
    vals=[int.from_bytes(c,'big') for c in ch]
    if how in('word','lrand','v7'): # 31-bit / 15-bit outputs: top bit(s) must be zero to be representable
        pass
    return vals
def solve(kind,how,data,order,W,timeout_s,seed_hint=None):
    s0,st=gen_states(kind,W)
    tv=targets(data,how,order)
    width={'word':31,'mrand':32,'lrand':31,'byte_hi':8,'byte_lo':8,'half_hi':16,'half_lo':16,'v7':15}[how]
    for v in tv:
        if v>=1<<width: return 'unrepresentable (chunk exceeds output width)',None
    sol=Solver(); sol.set('timeout',timeout_s*1000)
    outs=[chunk(kind,st[i],how) for i in range(1,W+1)]
    idx=[BitVec(f'i{j}',8) for j in range(len(tv))]
    for j,v in enumerate(tv):
        sol.add(ULT(idx[j],W))
        if j: sol.add(ULT(idx[j-1],idx[j]))
        sol.add(Or([And(idx[j]==i, outs[i]==BitVecVal(v,width)) for i in range(W)]))
    if kind=='bsd': sol.add(s0!=0)
    t=time.time(); r=sol.check(); dt=time.time()-t
    if r==sat:
        m=sol.model(); return f'SAT in {dt:.1f}s seed={m[s0].as_long():#x} idx={[m[i].as_long() for i in idx]}',dt
    return f'{r} in {dt:.1f}s',dt
if __name__=='__main__':
    W=int(sys.argv[1]) if len(sys.argv)>1 else 32; T=int(sys.argv[2]) if len(sys.argv)>2 else 600
    print('== control 1: KEA ra as BSD rand full words, LS first (truth: seed 1, idx 0,4,8,12,16)')
    print(solve('bsd','word',KEA_RA,'LS',W,T)[0])
    # control 2: planted lrand48 byte_hi draws with gaps
    rs=random.Random(7); seed=rs.getrandbits(48); x=seed; outs=[]
    for i in range(W): x=(x*0x5DEECE66D+0xB)&((1<<48)-1); outs.append(x>>40)
    pos=sorted(rs.sample(range(W),20)); planted=bytes(outs[p] for p in pos)
    print(f'== control 2: planted lrand48 byte_hi, seed={seed:#x} idx={pos}')
    print(solve('lrand48','byte_hi',planted,'MS',W,T)[0])
