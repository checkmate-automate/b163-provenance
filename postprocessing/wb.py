# What would B-163 have been if launched at halved-clock value t with the binary pipeline?
import sys,time,hashlib,json,cypari2
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__file__),'..','common')); import audit
pari=cypari2.Pari(); pari.allocatemem(10**9)
M=163; F=(1<<163)|(1<<7)|(1<<6)|(1<<3)|1; R=audit.matrix(M,F)
pari("g=ffgen((x^163+x^7+x^6+x^3+1)*Mod(1,2),'g)")
A,C,MOD=0x5DEECE66D,0xB,1<<48
def run(t,maxc=3000):
    x=((t&0xffffffff)<<16)|0x330E; out=[]
    for k in range(1,maxc+1):
        ws=[]
        for _ in range(5):
            x=(A*x+C)%MOD; ws.append(x>>17)
        seed=b''.join(w.to_bytes(4,'big') for w in ws).hex()
        bn=audit.expand(seed,M)
        if bn==0: continue
        bp=audit.convert(bn,R)
        n=int(pari("ellcard(ellinit([1,1,0,0,subst(Pol(binary(%d))*Mod(1,2),x,g)]))"%bp))
        if n%2==0 and pari.isprime(n//2):
            out.append((k,seed,'%x'%bn,'%x'%bp,n))
            return out
    return out
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2]); res={}
    t0=time.time()
    for t in range(lo,hi):
        r=run(t); res[t]=r
        if r: print(t,r[0][0],r[0][1],flush=True)
    json.dump(res,open('wb_%d_%d.json'%(lo,hi),'w'))
    print('time %.0f'%(time.time()-t0),file=sys.stderr)
