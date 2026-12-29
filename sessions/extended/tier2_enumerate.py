# Tier 2 (long-running, run on your own machine): continue each lrand48 session stream far past the accepted candidate,
# count every residue candidate with SEA early abort, and append one JSON line per candidate to <session>.jsonl.
# Resumable: restart with the same arguments and it continues from the last index written.
#   python3 tier2_enumerate.py p224 100000        # candidates 1..100000 of the P-224 session
# Each valid (prime-order) curve gets: n, t, seconds spent in ellsea, both roots for p = 3 mod 4 (root/twist).
import hashlib,sys,os,json,time,cypari2
pari=cypari2.Pari(); pari.allocatemem(2*10**9)
A,C,M=0x5DEECE66D,0xB,1<<48
S={'p192':((1<<192)-(1<<64)-1,863966734),'p224':((1<<224)-(1<<96)+1,891607927),'p256':((1<<256)-(1<<224)+(1<<192)+(1<<96)-1,871696354),
   'p384':((1<<384)-(1<<128)-(1<<96)+(1<<32)-1,872952608),'p521':((1<<521)-1,871002724)}
def stream(t):
    x=((t&0xffffffff)<<16)|0x330E
    while True:
        x=(A*x+C)%M; yield (x>>17)>>23
def expand(sb,p):
    L=p.bit_length(); s=(L-1)//160; h=L-160*s-1
    out=int.from_bytes(hashlib.sha1(sb.to_bytes(20,'big')).digest(),'big')&((1<<h)-1)
    for i in range(1,s+1): out=(out<<160)|int.from_bytes(hashlib.sha1(((sb+i)%(1<<160)).to_bytes(20,'big')).digest(),'big')
    return out
name=sys.argv[1]; N=int(sys.argv[2]); p,t=S[name]; out=name+'.jsonl'
done=0
if os.path.exists(out):
    with open(out) as f:
        for line in f: done=max(done,json.loads(line)['k'])
g=stream(t); fo=open(out,'a'); t0=time.time(); nres=0
for k in range(1,N+1):
    sb=int.from_bytes(bytes(next(g) for _ in range(20)),'big')
    if k<=done: continue
    c=expand(sb,p); rec={'k':k,'seed':'%040x'%sb}
    if c==0: rec['status']='c0'
    else:
        r=(-27*pow(c,-1,p))%p
        if pow(r,(p-1)//2,p)!=1: rec['status']='nonsquare'
        else:
            nres+=1
            b=pow(r,(p+1)//4,p) if p%4==3 else int(pari.sqrt(pari.Mod(r,p)).lift()); rec['b']='%x'%b
            res={}
            for lab,bb in (('root',b),('negroot',p-b)) if p%4==3 else (('root',b),):
                E=pari.ellinit([pari.Mod(-3,p),pari.Mod(bb,p)]); t1=time.time(); n=int(pari.ellsea(E,1)); dt=time.time()-t1
                if n==0: res[lab]={'status':'composite-early','sec':round(dt,2)}
                else: res[lab]={'status':'prime' if pari.isprime(n) else 'composite','n':str(n),'t':str(p+1-n),'sec':round(dt,2)}
            rec['status']='counted'; rec['roots']=res
            if any(v['status']=='prime' for v in res.values()): print('VALID k=%d %s'%(k,rec['seed']),flush=True)
    fo.write(json.dumps(rec)+'\n'); fo.flush()
    if k%500==0: print('..%d  %.0fs'%(k,time.time()-t0),file=sys.stderr,flush=True)
print('done',name,N)
