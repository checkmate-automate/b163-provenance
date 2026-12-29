import sys, random, math, itertools
from fpylll import IntegerMatrix, LLL, CVP, GSO, FPLLL
FPLLL.set_precision(240)
SEEDS = {
 'P-192':'3045AE6FC8422F64ED579528D38120EAE12196D5','P-224':'BD71344799D5C7FCDC45B59FA3B9AB8F6A948BC5',
 'P-256':'C49D360886E704936A6678E1139D26B7819F7E90','P-384':'A335926AA319A27A1D00896A6773A4827ACDAC73',
 'P-521':'D09E8800291CB85396CC6717393284AAA0DA64BA','B-163':'85E25BFE5C86226CDB12016F7553F9D0E693A268',
 'B-233':'74D59FF07F6B413D0EA14B344B20A2DB049B50C3','B-283':'77E2B07370EB0F832A6DD5B62DFC88CD06BB84BE',
 'B-409':'4099B5A457F9D69F79213D094C4BCD4D4262210B','B-571':'2AA058F73A0E33AB486B0F610410C53A7F132310'}
GENS = {'drand48':(0x5DEECE66D,0xB,48),'ansi31':(1103515245,12345,31),'ansi32':(1103515245,12345,32),
 'msvc':(214013,2531011,32),'borland':(22695477,1,32),'numrec':(1664525,1013904223,32),'vax':(69069,1,32),
 'randu':(65539,0,31),'mmix64':(6364136223846793005,1442695040888963407,64)}
def chunks(seedbytes, S, order):
    """order: (reverse_chunks, swap_within)"""
    rev, swap = order
    if S==4:
        nib=[]
        for b in seedbytes: nib += ([b&15,b>>4] if swap else [b>>4,b&15])
        return nib[::-1] if rev else nib
    n=S//8; out=[]
    for i in range(0,len(seedbytes),n):
        c=seedbytes[i:i+n]
        out.append(int.from_bytes(c,'little' if swap else 'big'))
    return out[::-1] if rev else out
def stride_params(a,c,s,B):
    M=1<<B; A=1; C=0
    for _ in range(s): C=(a*C+c)%M; A=(a*A)%M
    return A,C
_cache={}
def basis(A,M,n):
    key=(A,M,n)
    if key not in _cache:
        rows=[[pow(A,i,M) for i in range(n)]]
        for i in range(1,n):
            r=[0]*n; r[i]=M; rows.append(r)
        Bm=IntegerMatrix.from_matrix(rows); LLL.reduction(Bm)
        G=GSO.Mat(Bm,float_type='mpfr'); G.update_gso(); _cache[key]=(Bm,G)
    return _cache[key]
def solve(ys, w, j, A, C, B):
    """ys: w-bit chunks = bits [j,j+w) of successive states. Return state mod 2^(j+w) or None."""
    if any(y>>w for y in ys): return None
    M=1<<(j+w); A%=M; C%=M
    def check(x):
        for y in ys:
            if (x>>j)!=y: return False
            x=(A*x+C)%M
        return True
    if j==0:
        return ys[0] if check(ys[0]) else None
    n=min(len(ys), -(-j//w)+5)
    if n*w <= j+w: return 'UNDERDETERMINED'
    Bm,G=basis(A,M,n)
    t=[]; Ai=1; ci=0
    for i in range(n):
        k=(Ai*(ys[0]<<j)+ci-(ys[i]<<j))%M
        t.append((1<<(j-1))-k)
        ci=(A*ci+C)%M; Ai=(Ai*A)%M
    co=G.babai(tuple(t))
    z0=sum(int(co[i])*int(Bm[i,0]) for i in range(n))
    for d in (0,):
        if 0<=z0<(1<<j):
            x=(ys[0]<<j)|z0
            if check(x): return x
    return None
def variants():
    for S,ws in ((8,(8,7)),(16,(16,15)),(32,(32,31)),(4,(4,))):
        for w in ws:
            yield S,w
if __name__=='__main__':
    mode=sys.argv[1]; names=sys.argv[2].split(',')
    rng=random.Random(1)
    if mode=='validate':
        bad=tot=und=0
        for g in names:
            a,c,B=GENS[g]
            for S,w in variants():
                if w>B: continue
                for j in range(0,B-w+1):
                    for s in (1,3):
                        A,C=stride_params(a,c,s,B)
                        x=rng.getrandbits(B); N=160//S; ys=[]; x0=x
                        for _ in range(N):
                            ys.append((x>>j)&((1<<w)-1)); x=(A*x+C)%(1<<B)
                        r=solve(ys,w,j,A,C,B); tot+=1
                        if r=='UNDERDETERMINED': und+=1
                        elif r!=x0%(1<<(j+w)): bad+=1; print('MISS',g,S,w,j,s)
        print('validation',names,'cases',tot,'missed',bad,'underdetermined',und); sys.exit()
    hits=0; tests=0; und=set()
    for g in names:
        a,c,B=GENS[g]
        for S,w in variants():
            if w>B: continue
            strides=range(1,7) if S!=4 else range(1,4)
            for s in strides:
                A,C=stride_params(a,c,s,B)
                for j in range(0,B-w+1):
                    for name,hx in SEEDS.items():
                        sb=bytes.fromhex(hx)
                        for order in itertools.product((0,1),(0,1)):
                            if S==8 and order[1]: continue
                            ys=chunks(sb,S,order); tests+=1
                            r=solve(ys,w,j,A,C,B)
                            if r=='UNDERDETERMINED': und.add((g,S,w,j)); continue
                            if r is not None:
                                hits+=1
                                print('HIT',name,'gen',g,'slot',S,'w',w,'j',j,'stride',s,'rev/swap',order,'state mod 2^%d = %#x'%(j+w,r),flush=True)
    print('done',names,'tests',tests,'hits',hits,'underdetermined configs',sorted(und))
