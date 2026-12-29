# Interleaving (stride) sweep: every k-th output of an LCG is itself an LCG with (A^k, C*(1+A+..+A^(k-1))).
# Targets B-163, FIPS 186 App 5 SEED and XKEY; generators as in prefix_lattice; packings bytes/16-bit/words; strides 1..32.
import sys; sys.path.insert(0,'b163-provenance/generators')
from prefix_lattice import solve
GENS={'drand48':(0x5DEECE66D,0xB,1<<48),'msvc':(214013,2531011,1<<32),'ansi-c32':(1103515245,12345,1<<32),'bsd31':(1103515245,12345,1<<31),
      'vax69069':(69069,1,1<<32),'mmix':(6364136223846793005,1442695040888963407,1<<64),'nr-ranqd1':(1664525,1013904223,1<<32),
      'java48':(0x5DEECE66D,0xB,1<<48),'borland':(22695477,1,1<<32),'cray-ranf':(44485709377909,0,1<<48)}
TARGETS={'B163':0x85e25bfe5c86226cdb12016f7553f9d0e693a268,'SEED':0xd5014e4b60ef2ba8b6211b4062ba3224e0427dd3,'XKEY':0xbd029bbe7f51960bcf9edb2b61f06f0feb5a38b6}
def forms(T):
    b=T.to_bytes(20,'big'); return {'fwd':b,'byte-rev':b[::-1],'bit-rev':int(bin(T)[2:].zfill(160)[::-1],2).to_bytes(20,'big')}
def stride_consts(A,C,M,k):
    Ak=pow(A,k,M); Ck=0
    for _ in range(k): Ck=(A*Ck+C)%M
    return Ak,Ck
def run(targets,maxk=32):
    hits=[]
    for tn,T in targets.items():
        for fn,b in forms(T).items():
            for g,(A,C,M) in GENS.items():
                sb=M.bit_length()-1
                for k in range(1,maxk+1):
                    Ak,Ck=stride_consts(A,C,M,k)
                    # 8-bit chunks (20 of them) at several output windows
                    for shift in sorted(set([sb-8,sb-9,sb-16,16,17,8,0])):
                        if shift<0 or shift+8>sb: continue
                        r=solve(list(b),8,shift,Ak,Ck,M)
                        if r is not None: hits.append((tn,fn,g,k,'bytes',shift,hex(r)))
                    # 16-bit chunks (10)
                    hw=[int.from_bytes(b[2*i:2*i+2],'big') for i in range(10)]
                    for shift in sorted(set([sb-16,sb-17,16,0])):
                        if shift<0 or shift+16>sb: continue
                        r=solve(hw,16,shift,Ak,Ck,M)
                        if r is not None: hits.append((tn,fn,g,k,'half',shift,hex(r)))
                    # 32-bit words (5)
                    ws=[int.from_bytes(b[4*i:4*i+4],'big') for i in range(5)]
                    for shift in sorted(set([sb-32,16,0])):
                        if shift<0 or shift+32>sb: continue
                        r=solve(ws,32,shift,Ak,Ck,M)
                        if r is not None: hits.append((tn,fn,g,k,'words',shift,hex(r)))
    return hits
# control: B-163-shaped target planted from drand48 top bytes at stride 5, and from vax 32-bit words at stride 3
A,C,M=GENS['drand48']; x=(123456<<16)|0x330E; p=[]
for i in range(100): x=(A*x+C)%M; p.append((x>>17)>>23)
ctl1=int.from_bytes(bytes(p[0:100:5]),'big')
A,C,M=GENS['vax69069']; x=987654321; w=[]
for i in range(15): x=(A*x+C)%M; w.append(x)
ctl2=int.from_bytes(b''.join(v.to_bytes(4,'big') for v in w[0:15:3]),'big')
ch=run({'CTL1':ctl1,'CTL2':ctl2},maxk=6)
assert any(h[0]=='CTL1' and h[2]=='drand48' and h[3]==5 for h in ch), ch
assert any(h[0]=='CTL2' and h[2]=='vax69069' and h[3]==3 for h in ch), ch
print('controls ok:',[h for h in ch if h[3] in (5,3)][:4])
hits=run(TARGETS,maxk=32)
print('target hits:',hits if hits else 'NONE')
