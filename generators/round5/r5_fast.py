import sys,os,hashlib,csv,struct
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','common')); import audit,cypari2
pari=cypari2.Pari(); pari.allocatemem(2**30)
SEED='85e25bfe5c86226cdb12016f7553f9d0e693a268'; S=bytes.fromhex(SEED); S0=int(SEED,16)
f163=(1<<163)|0xC9; R=audit.matrix(163,f163); bNB=audit.convert(audit.expand(SEED,163),R)
el=lambda v:(' + '.join('t^%d'%i for i in range(v.bit_length()) if v>>i&1)) or '0'
def card(a,b):
    return int(pari("my(g=ffgen(Mod(1,2)*(%s),'t)); ellcard(ellinit([1,%d,0,0,subst(%s,'t,g)],g))"%(el(f163),a,el(b))))
# ---- 1. cofactor-4 reading
N1=card(1,bNB); N0=card(0,bNB)
print('item 1: a=1 N=2*prime:',N1%2==0 and bool(pari.isprime(N1//2)),'  a=0 N=%d: N/4 prime: %s, N/2 prime: %s'%(N0, N0%4==0 and bool(pari.isprime(N0//4)), N0%2==0 and bool(pari.isprime(N0//2))))
# control: B-233 with a=0 is not valid but a=1 is
# ---- corpus and orientations
corpus=set()
for r in csv.DictReader(open(os.path.join(HERE,'..','..','common','seeds.csv'))): corpus.add(r['seed'].lower())
for l in open(os.path.join(HERE,'..','chains_corpus_all.txt')):
    p=l.split()
    if len(p)>=2: corpus.add(p[1].lower())
corpus={c for c in corpus if c!=SEED}
def orient(b):
    rb=lambda x:int('{:08b}'.format(x)[::-1],2)
    return {'seed':b,'byterev':b[::-1],'bitrev':bytes(rb(x) for x in b[::-1]),'bitsinbytes':bytes(rb(x) for x in b),'nibble':bytes(((x<<4)&0xf0)|(x>>4) for x in b)}
TG={o:v.hex() for o,v in orient(S).items()}
# ---- 2. forward chains from B-163 vs corpus (prefix-18 match on 40-hex corpus values; any-length values: exact)
cor18={c[:36]:c for c in corpus if len(c)==40}; corall=corpus
hits=[]
for name,H in (('sha1',lambda m:hashlib.sha1(m).digest()),('sha1x2',lambda m:hashlib.sha1(hashlib.sha1(m).digest()).digest()),('ripemd',lambda m:hashlib.new('ripemd160',m).digest())):
    for o,start in orient(S).items():
        x=start
        for k in range(1,1000001):
            x=H(x); hx=x.hex()
            if hx[:36] in cor18 or hx in corall: hits.append((name,o,k,hx))
        # hex-string chain
        x=start.hex().encode()
        for k in range(1,100001):
            x=H(x); hx=x.hex()
            if hx[:36] in cor18 or hx in corall: hits.append((name+'-hex',o,k,hx))
            x=hx.encode()
print('item 2: forward chains (1e6 binary, 1e5 hex, 3 hashes, 5 orientations) hits:',hits)
# ---- 3. raw proximity: seed (5 orientations) within +-2^24 of any corpus value (as integers), and corpus value within window of seed
near=[]
ints={int(c,16):c for c in corpus}
for o,v in TG.items():
    t=int(v,16)
    for ci,c in ints.items():
        d=t-ci
        if abs(d)<=1<<24: near.append((o,c,d))
        # also compare on the top 18 bytes (low 16 bits free): identical prefix
        if len(c)==40 and c[:36]==v[:36]: near.append((o,c,'prefix18'))
print('item 3: raw proximity hits:',near)
# ---- 4. Park-Miller 16807 / Lehmer 48271 / 69621 mod 2^31-1: words of the seed as consecutive outputs (full-width, so x_{i+1}=a*x_i mod M directly)
M=(1<<31)-1
def words(b,w):
    bits=''.join('{:08b}'.format(x) for x in b); return [int(bits[i:i+w],2) for i in range(0,len(bits)-w+1,w)]
pm=[]
for a in (16807,48271,69621,40692,630360016):
    for o,v in orient(S).items():
        for w in (31,32):
            for off in range(0,8):
                bits=''.join('{:08b}'.format(x) for x in v)[off:]; ws=[int(bits[i:i+w],2) for i in range(0,len(bits)-w+1,w)]
                ws=[x&M for x in ws]
                ok=sum(1 for i in range(len(ws)-1) if (ws[i]*a)%M==ws[i+1])
                if ok>=2: pm.append((a,o,w,off,ok))
        # bytes: high byte of each output (x>>23) — lattice-free: brute over x0 is 2^31 per a; do top-8-bit model via exhaustive? 2^31*5 ops ~ seconds in C; skip here, see r5_pm.c
print('item 4: Park-Miller full-word consecutive-output matches (>=2 of 4 transitions):',pm)
# ---- 6. Java SHA1PRNG setSeed(long): out = SHA1(SHA1(8-byte seed)); seeds = unix seconds 1996-2000 BE and LE, also ms = seconds*1000
T18={v[:36] for v in TG.values()}
jh=[]
for t in range(820454400,946684800):
    for b in (struct.pack('>q',t),struct.pack('<q',t),struct.pack('>q',t*1000),struct.pack('<q',t*1000)):
        h=hashlib.sha1(hashlib.sha1(b).digest()).hexdigest()
        if h[:36] in T18: jh.append((t,b.hex(),h))
print('item 6: Java SHA1PRNG(setSeed(long)) unix seconds/ms*1000 1996-2000 hits:',jh)
