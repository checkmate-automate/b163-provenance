# Items 4-5: fingerprint the base points of B-233..B-571 and the withdrawn June K-163 point, in polynomial and normal basis:
# packing signature (top bits of 32-bit words), zero bytes, truncated-LCG lattice (drand48 top-8 and 31-bit words, incl. prefix-only),
# small size / scan-origin style properties, and FreeLIP zrandom 1998 direct-x model (low-bit 30-bit digits).
import sys,os,csv,subprocess,re; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common')); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','generators'))
import audit
from prefix_lattice import solve
def grab(c):
    t=subprocess.run(['openssl','ecparam','-name',c,'-param_enc','explicit','-text','-noout'],capture_output=True,text=True).stdout
    g=re.search(r'Generator \(uncompressed\):\s*((?:[0-9a-f]{2}:?\s*)+)',t).group(1).replace(':','').replace(' ','').replace('\n','')
    g=int(g,16); 
    return g
fields={r['curve']:(int(r['m']),int(r['polynomial'],16)) for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common','inputs.csv')))}
pts={}
for c,(m,f) in fields.items():
    L=(m+7)//8; g=grab(c); gx=(g>>(8*L))&((1<<(8*L))-1); gy=g&((1<<(8*L))-1)
    R=audit.matrix(m,f); inv=audit.inverse(R)
    pts[c]={'poly':(m,gx,gy),'normal':(m,inv(gx),inv(gy))}
# June K-163 point (normal basis, from E001b)
pts['June-K163']={'normal':(163,0x7fde7c49855ceb00dbd1a01031b46ea59572fa7c2,0x3cc314ada05d68f5bc68a03fa2a51532676976740)}
A,C,M=0x5DEECE66D,0xB,1<<48
def words(v,m):
    nb=(m+31)//32; return [(v>>(32*i))&0xffffffff for i in range(nb-1,-1,-1)]
def report(name,basis,m,x,y):
    out=[]
    for lab,v in (('x',x),('y',y)):
        ws=words(v,m); tops=''.join(str(w>>31) for w in ws[1:]) # skip the partial top word
        bs=v.to_bytes((m+7)//8,'big'); zeros=sum(1 for b in bs if b==0)
        # lattices on the full-size words (bit31 clear required) and bytes, top-8
        full=[w for w in ws[1:]]
        lat31=solve([w&0x7fffffff for w in full],31,17,A,C,M) if all(w>>31==0 for w in full) and len(full)>=4 else None
        lat8=solve(list(bs[1:17]),8,40,A,C,M)
        lat8b=solve(list(bs[-16:]),8,40,A,C,M)
        out.append('%s: topbits=%s zeros=%d lat31=%s lat8-prefix=%s lat8-suffix=%s bits=%d'%(lab,tops,zeros,lat31 is not None,lat8 is not None,lat8b is not None,v.bit_length()))
    print('%-12s %-7s '%(name,basis)+' | '.join(out))
for c,d in pts.items():
    for basis,(m,x,y) in d.items(): report(c,basis,m,x,y)
# controls for the lattice path: an lrand48 word packing and a byte packing
x=(99<<16)|0x330E; ws=[]
for i in range(8): x=(A*x+C)%M; ws.append(x>>17)
assert solve(ws,31,17,A,C,M) is not None
x=(5<<16)|0x330E; bs=[]
for i in range(16): x=(A*x+C)%M; bs.append((x>>17)>>23)
assert solve(bs,8,40,A,C,M) is not None
print('lattice controls ok')

# cofactor-2 preimages of each B-curve base point (from halfpoints.json), both bases
import json
hp=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'halfpoints.json')))
for c,(m,f) in fields.items():
    if c not in hp: continue
    R=audit.matrix(m,f); inv=audit.inverse(R)
    for i,hx in enumerate(hp[c]['half']):
        x=int(hx[0],16) if isinstance(hx,list) else int(hx,16)
        for basis,v in (('poly',x),('normal',inv(x))):
            nb=(m+31)//32; ws=[(v>>(32*j))&0xffffffff for j in range(nb-1,-1,-1)][1:]
            tops=''.join(str(w>>31) for w in ws); bs=v.to_bytes((m+7)//8,'big')
            lat31=solve([w&0x7fffffff for w in ws],31,17,A,C,M) if all(w>>31==0 for w in ws) else None
            lat8=solve(list(bs[1:17]),8,40,A,C,M)
            print('%-10s half%d %-6s topbits=%s lat31=%s lat8=%s'%(c,i,basis,tops,lat31 is not None,lat8 is not None))
