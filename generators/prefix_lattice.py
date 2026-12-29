# Item 1: prefix-only lattices. Solve the drand48 truncated-LCG lattice on the first 16 bytes (prime packing, byte = lrand48>>23)
# and on the first 4 words (binary packing, word = lrand48 with bit 31 clear) of the seed and its reversals, leaving the tail free.
# Also the glibc/BSD/MSVC-style 32-bit LCGs on the first 16 bytes. Controls planted.
import numpy as np
from fpylll import IntegerMatrix, LLL
def solve(chunks,w,shift,A,C,M):
    n=len(chunks); Mm=1<<(shift+w) if (M&(M-1))==0 else M
    ai=[pow(A,i,Mm) for i in range(n)]; ci=[0]
    for i in range(1,n): ci.append((A*ci[-1]+C)%Mm)
    B=IntegerMatrix(n,n)
    for i in range(n): B[0,i]=ai[i]
    for i in range(1,n): B[i,i]=Mm
    LLL.reduction(B); Bm=np.array([[int(B[i,j]) for j in range(n)] for i in range(n)],dtype=object); Bf=np.array(Bm,dtype=float)
    Q=np.zeros_like(Bf)
    for i in range(n):
        Q[i]=Bf[i]
        for j in range(i): Q[i]-=(np.dot(Bf[i],Q[j])/np.dot(Q[j],Q[j]))*Q[j]
    t=np.array([(c<<shift)-ci[i] for i,c in enumerate(chunks)],dtype=float); res=np.zeros(n,dtype=object)
    for i in range(n-1,-1,-1):
        k=round(np.dot(t,Q[i])/np.dot(Q[i],Q[i])); t=t-k*Bf[i]; res=res+k*Bm[i]
    x0=int(res[0])%Mm; x=x0
    for i in range(n):
        if i: x=(A*x+C)%Mm
        if ((x>>shift)&((1<<w)-1))!=chunks[i]: return None
    return x0
T=0x85e25bfe5c86226cdb12016f7553f9d0e693a268
forms={'seed':T.to_bytes(20,'big'),'byte-rev':T.to_bytes(20,'big')[::-1],'bit-rev':int(bin(T)[2:].zfill(160)[::-1],2).to_bytes(20,'big')}
GENS={'drand48':(0x5DEECE66D,0xB,1<<48),'msvc':(214013,2531011,1<<32),'ansi-c':(1103515245,12345,1<<32),'bsd':(1103515245,12345,1<<31),'vax':(69069,1,1<<32),'mmix':(6364136223846793005,1442695040888963407,1<<64),'nr-ranqd1':(1664525,1013904223,1<<32)}
hits=[]
for name,b in forms.items():
    for g,(A,C,M) in GENS.items():
        sb=M.bit_length()-1
        for L in (16,12):       # prefix lengths in bytes
            # byte chunks: byte = top 8 bits of various output windows
            for shift in sorted(set([sb-8, sb-9, 16, 17, 0, max(sb-16,0)])):
                if shift<0 or shift+8>sb: continue
                r=solve(list(b[:L]),8,shift,A,C,M)
                if r is not None: hits.append((name,g,'bytes',L,shift,hex(r)))
        # 32-bit words with bit 31 clear (lrand48-style) and full 32-bit words, first 4 words
        ws=[int.from_bytes(b[4*i:4*i+4],'big') for i in range(4)]
        for shift,w in ((sb-31,31),(sb-32,32)):
            if shift<0: continue
            cs=[x&((1<<w)-1) for x in ws]
            if w==31 and any(x>>31 for x in ws): continue
            r=solve(cs,w,shift,A,C,M)
            if r is not None: hits.append((name,g,'words',4,shift,hex(r)))
# controls: drand48 prime packing with corrupted tail; binary packing first 4 words with garbage 5th
A,C,M=GENS['drand48']; x=(4242<<16)|0x330E; p=[]
for i in range(20): x=(A*x+C)%M; p.append((x>>17)>>23)
pb=bytes(p[:16])+b'\xff\xff\xff\xff'
assert solve(list(pb[:16]),8,40,A,C,M) is not None, 'control 1 failed'
x=(777<<16)|0x330E; ws=[]
for i in range(4): x=(A*x+C)%M; ws.append(x>>17)
assert solve(ws,31,17,A,C,M) is not None, 'control 2 failed'
print('controls ok; B-163 prefix hits:',hits)
