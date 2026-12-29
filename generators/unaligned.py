# Unaligned chunkings: read the 160-bit B-163 seed (and its byte/bit reversals) as a bit string, skip `off` bits, cut
# chunks of width w, and test whether consecutive chunks are the top-w (or low-w) bits of consecutive drand48 outputs
# (31-bit lrand48 values, or full 32-bit mrand48 values) via the truncated-LCG lattice.  Controls planted at the end.
import sys
from fpylll import IntegerMatrix, LLL
A=0x5DEECE66D; C=0xB; M=1<<48
def recover(chunks,w,shift):
    M=1<<(shift+w)   # an LCG mod 2^48 reduces consistently mod 2^k: treat the chunk as the top w bits of the state mod 2^(shift+w)
    # chunk_i = (X_i >> shift) & (2^w-1), X_i consecutive 48-bit states; known a,c.  Standard lattice: find X_0.
    n=len(chunks); 
    # express X_i = a^i X_0 + c_i mod M; unknown low part below shift and high part above shift+w
    # Use the classic approach: y_i = chunk_i << shift; X_i = y_i + lo_i + hi_i*2^(shift+w); treat unknowns lo_i (< 2^shift) and hi_i (< 2^(48-shift-w))
    # Simplify: if shift+w == 48 (top bits) only lo_i unknown -> standard Frieze et al.  Otherwise brute-force hi_0 is impossible; use two-sided via lattice on differences.
    # We handle the top-bits case exactly and the low-bits case by solving for the 'rest' with an extended lattice.
    Y=[c<<shift for c in chunks]
    # X_i = a^i X_0 + c_i ; so X_i - a^i X_0 ≡ c_i; with X_i = Y_i + e_i, |e_i| < 2^shift (+ high part if any)
    ai=[pow(A,i,M) for i in range(n)]
    ci=[0]
    for i in range(1,n): ci.append((A*ci[-1]+C)%M)
    # lattice: rows for e vector: e_i = X_i - Y_i.  Standard: find small vector in {(x_1..x_{n-1}) : x_i ≡ a^i x_0 + c_i - Y_i}; use Babai on CVP
    B=IntegerMatrix(n,n)
    for i in range(n): B[0,i]=ai[i]
    for i in range(1,n): B[i,i]=M
    LLL.reduction(B)
    t=[(Y[i]-ci[i]) for i in range(n)]  # want a^i x0 close to t_i mod M, i.e. lattice vector near t
    # Babai nearest plane
    import numpy as np
    Bm=np.array([[int(B[i,j]) for j in range(n)] for i in range(n)],dtype=object)
    # Gram-Schmidt in floats
    Bf=np.array(Bm,dtype=float); Q=np.zeros_like(Bf); mu=np.zeros((n,n))
    for i in range(n):
        Q[i]=Bf[i]
        for j in range(i):
            mu[i,j]=np.dot(Bf[i],Q[j])/np.dot(Q[j],Q[j]); Q[i]-=mu[i,j]*Q[j]
    v=np.array(t,dtype=float); res=np.zeros(n,dtype=object)
    for i in range(n-1,-1,-1):
        c=round(np.dot(v,Q[i])/np.dot(Q[i],Q[i])); v=v-c*Bf[i]; res=res+c*Bm[i]
    X=[int(res[i])%M for i in range(n)]
    x0=X[0]%M
    x=x0; ok=True
    for i in range(n):
        if i: x=(A*x+C)%M
        if ((x>>shift)&((1<<w)-1))!=chunks[i]: ok=False;break
    return x0 if ok else None
def bits(v): return bin(v)[2:].zfill(160)
T=0x85e25bfe5c86226cdb12016f7553f9d0e693a268
TB=int.from_bytes(T.to_bytes(20,'big')[::-1],'big'); TR=int(bits(T)[::-1],2)
targets={'seed':T,'byte-rev':TB,'bit-rev':TR}
def scan(name,val,quiet=True):
    s=bits(val); hits=[]
    for w in range(8,33):
        for off in range(0,w):
            cs=[int(s[off+i*w:off+(i+1)*w],2) for i in range((160-off)//w)]
            if len(cs)<4: continue
            for shift,label in ((48-w,'top w bits of lrand48/mrand48 output'),(17,'low w bits of lrand48 output'),(16,'low w bits of mrand48 output')):
                if shift+w>48 or shift<0: continue
                r=recover(cs,w,shift)
                if r is not None: hits.append((name,w,off,label,hex(r)))
    return hits
if __name__=='__main__':
    # control: plant 6 consecutive lrand48 outputs as 31-bit chunks at offset 5 (truncated to 160 bits)
    x=((123456789<<16)|0x330E); outs=[]
    for i in range(6): x=(A*x+C)%M; outs.append(x>>17)
    st='0'*5+''.join(bin(o)[2:].zfill(31) for o in outs); st=st[:160]
    ctrl=int(st,2); h=scan('control',ctrl); print('control hits:',h[:2])
    assert any(hh[1]==31 and hh[2]==5 for hh in h), 'control not recovered'
    # second control: 16-bit low chunks of lrand48 at offset 3
    x=((987654321<<16)|0x330E); outs=[]
    for i in range(10): x=(A*x+C)%M; outs.append((x>>17)&0xffff)
    st='0'*3+''.join(bin(o)[2:].zfill(16) for o in outs); st=st[:160]
    h2=scan('control2',int(st,2)); print('control2 hits:',[x for x in h2 if x[1]==16][:2])
    assert any(hh[1]==16 and hh[2]==3 for hh in h2), 'control2 not recovered'
    allh=[]
    for nm,v in targets.items(): allh+=scan(nm,v)
    print('B-163 hits:',allh)
