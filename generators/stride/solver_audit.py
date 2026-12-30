import sys, hashlib, os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prefix_lattice import solve
B=0x85e25bfe5c86226cdb12016f7553f9d0e693a268
T={'B163':B,'SEED':0xd5014e4b60ef2ba8b6211b4062ba3224e0427dd3,'XKEY':0xbd029bbe7f51960bcf9edb2b61f06f0feb5a38b6}
A48,C48,M48=0x5DEECE66D,0xB,1<<48
def bits(v,n=160): return bin(v)[2:].zfill(n)
hits=[]
# (1) contiguous raw 48-bit drand48 states inside the 160 bits, any bit offset, both bit orders
for n,v in T.items():
    for form,s in (('fwd',bits(v)),('bitrev',bits(v)[::-1])):
        for off in range(0,160-96+1):
            s1=int(s[off:off+48],2); s2=int(s[off+48:off+96],2)
            if (A48*s1+C48)%M48==s2: hits.append((n,'raw48',form,off))
# (2) contiguous 31-bit outputs (lrand48 / 2^31 LCGs), any bit offset 0..30, both bit orders, seed-free
def fit31(seq,gen):
    if gen=='lrand48':
        for t in range(1<<17):
            x=(seq[0]<<17)|t; ok=True
            for j in range(1,len(seq)):
                x=(A48*x+C48)%M48
                if (x>>17)!=seq[j]: ok=False;break
            if ok: return True
        return False
    a,c=gen; M=1<<31
    return all((a*seq[i]+c)%M==seq[i+1] for i in range(len(seq)-1))
for n,v in T.items():
    for form,s in (('fwd',bits(v)),('bitrev',bits(v)[::-1])):
        for off in range(31):
            seq=[int(s[off+31*i:off+31*i+31],2) for i in range(4)]
            for gen in ('lrand48',(1103515245,12345),(65539,0)):
                if fit31(seq,gen): hits.append((n,'contig31',form,off,gen))
# (3) contiguous 15-bit outputs of SVR4/ANSI-style rand() ((x>>16)&0x7fff) and MSVC, any bit offset, by lattice
for n,v in T.items():
    for form,s in (('fwd',bits(v)),('bitrev',bits(v)[::-1])):
        for off in range(15):
            chunks=[int(s[off+15*i:off+15*i+15],2) for i in range(9)]
            for gn,(A,C) in (('svr4',(1103515245,12345)),('msvc',(214013,2531011))):
                r=solve(chunks,15,16,A,C,1<<32)
                if r is not None: hits.append((n,'contig15',form,off,gn,hex(r)))
# (4) per-word byte swap with bit-31 masked, lrand48 strides 1-16
def bsw(x): return int.from_bytes(x.to_bytes(4,'big'),'little')
for n,v in T.items():
    w=[(v>>(32*i))&0xffffffff for i in range(4,-1,-1)]
    for order,seq in (('MS',[bsw(x)&0x7fffffff for x in w]),('LS',[bsw(x)&0x7fffffff for x in w[::-1]])):
        for k in range(1,17):
            Ak=pow(A48,k,M48); Ck=0
            for _ in range(k): Ck=(A48*Ck+C48)%M48
            for t in range(1<<17):
                x=(seq[0]<<17)|t; ok=True
                for j in range(1,5):
                    x=(Ak*x+Ck)%M48
                    if (x>>17)!=seq[j]: ok=False;break
                if ok: hits.append((n,'bswap-masked lrand48',order,k)); break
# (5) curve-name strings hashed (SHA-1, MD5, SHA-1 of SHA-1), several formats
names=['B-163','B163','b-163','sect163r2','SECT163R2','NIST B-163','163','m=163','GF(2^163)','GF(2163)','binary 163','Binary163','K-163','B-163 seed','seed','SEED','curve 163','ansix9t2','c2tnb163','c2pnb163v1','NIST','FIPS 186-2','Jerry','Solinas','Jerry Solinas','NSA','rand','random','B-233','B-283','B-409','B-571','x9.62','X9.62','P1363','163r2','sect163r1','163 random','random 163','B163r2']
fmts=lambda s:[s,s+'\n',s+'\r\n',s+'\0',s.upper(),s.lower(),s+' ',' '+s]
for s0 in names:
    for s in fmts(s0):
        for h in (hashlib.sha1,hashlib.md5):
            d=int.from_bytes(h(s.encode()).digest()[:20],'big')
            if d==B or int.from_bytes(h(s.encode()).digest()[::-1][:20],'big')==B: hits.append(('name-hash',s0,h.__name__))
        d2=hashlib.sha1(hashlib.sha1(s.encode()).digest()).digest()
        if int.from_bytes(d2,'big')==B: hits.append(('name-hash2',s0))
print('hits:',hits or 'NONE')
