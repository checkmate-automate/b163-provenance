import random,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from modelB import *
W=32; rs=random.Random(11); seed=rs.getrandbits(31) or 1; x=seed; outs=[]
for i in range(W): x=(x*1103515245+12345)&0x7fffffff; outs.append(x)
for how,n,sh,mask in (('half_hi',10,15,0xffff),('byte_hi',20,23,0xff)):
    pos=sorted(rs.sample(range(W),n)); planted=b''.join(((outs[p]>>sh)&mask).to_bytes(2 if n==10 else 1,'big') for p in pos)
    print(f'== control bsd {how} seed={seed:#x} idx={pos}'); print(solve('bsd',how,planted,'MS',W,240)[0]); sys.stdout.flush()
