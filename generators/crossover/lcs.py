import subprocess,re,sys,random
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','common'))
from audit import matrix,inverse,h
from lib import grab
# ---- corpus: every field of every OpenSSL curve
names=[l.split(':')[0].strip() for l in subprocess.run(['openssl','ecparam','-list_curves'],capture_output=True,text=True).stdout.splitlines() if ':' in l]
corpus={}
for nm in names:
    try:
        t=subprocess.run(['openssl','ecparam','-name',nm,'-param_enc','explicit','-text','-noout','-conv_form','uncompressed'],capture_output=True,text=True,timeout=20).stdout
    except Exception: continue
    for key in ['Prime','Polynomial','A','B','Generator (uncompressed)','Order','Seed']:
        m=re.search(re.escape(key)+r':\s*(.*?)(?=\n[A-Z][A-Za-z ()]*:|\Z)',t,re.S)
        if not m: continue
        v=re.sub(r'[^0-9a-fA-F]','',m.group(1))
        if len(v)<24: continue
        if key.startswith('Generator'):
            g=v[2:]; L=len(g)//2; corpus[f'{nm}:Gx']=int(g[:L],16); corpus[f'{nm}:Gy']=int(g[L:],16)
        else: corpus[f'{nm}:{key}']=int(v,16)
# ---- other 1990s constants
extra={
'FIPS186:SEED':0xd5014e4b60ef2ba8b6211b4062ba3224e0427dd3,'FIPS186:XKEY':0xbd029bbe7f51960bcf9edb2b61f06f0feb5a38b6,
'FIPS186:x':0x2070b3223dba372fde1c0ffc7b2e3b498b260614,'FIPS186:k':0x358dad571462710f50e254cf1a376b2bdeaca7ea,
'FIPS186:q':0xc773218c737ec8ee993b4f2ded30f48edace915f,
'KEA:q':0x97ad85fd2b371ed069818ab3c6ee8773d9db029d,'KEA:ra':0x6201dd56237c228a3f54bc7e794bdf3241c67ea6,'KEA:xa':0x62319ac47de145180abd322c59e2b6002781e494,
'KEA:xb':0x63decdad4487eb7131dff4f51cfbae39446b9b3d,'KEA:rb':0x52bfa1d72f1cf0fb0ff6d5df15fb7483167eb0e7,'KEA:pad':0x72f1a87e92824198ab0b,
'SHA1:IV':0x67452301efcdab8998badcfe10325476c3d2e1f0,'SHA1:K':0x5a8279996ed9eba18f1bbcdcca62c1d6,
}
corpus.update(extra)
# ---- B-163 probes: seed, and b/Gx/Gy in polynomial and normal basis, n
c=grab('sect163r2'); r=matrix(163,c['f']); inv=inverse(r)
probes={'B163:seed':0x85e25bfe5c86226cdb12016f7553f9d0e693a268,'B163:b_poly':c['b'],'B163:b_nb':inv(c['b']),'B163:Gx_poly':c['gx'],'B163:Gx_nb':inv(c['gx']),'B163:Gy_poly':c['gy'],'B163:Gy_nb':inv(c['gy']),'B163:n':c['n']}
def bits(v,n=None): s=bin(v)[2:]; return s.zfill(n) if n else s
def lcs_bits(a,b):
    # longest common substring of two bit strings via DP on bytes of bit arrays (simple O(n*m) with early exit)
    la,lb=len(a),len(b); best=0; prev=[0]*(lb+1)
    for i in range(1,la+1):
        cur=[0]*(lb+1); ai=a[i-1]
        for j in range(1,lb+1):
            if ai==b[j-1]:
                v=prev[j-1]+1; cur[j]=v
                if v>best: best=v
        prev=cur
    return best
def variants(s): return {'fwd':s,'rev':s[::-1],'not':s.translate(str.maketrans('01','10'))}
res=[]
corp={k:bits(v) for k,v in corpus.items()}
for pn,pv in probes.items():
    ps=bits(pv,163 if 'seed' not in pn else 160)
    for cn,cs in corp.items():
        if cn.startswith('sect163r2') and pn.split(':')[1].split('_')[0] in cn: continue
        for vn,vs in variants(ps).items():
            res.append((lcs_bits(vs,cs),pn,cn,vn))
res.sort(reverse=True)
print('corpus values:',len(corp)); print('top matches:'); [print(x) for x in res[:15]]
# null calibration: 20 random 160-bit probes against the same corpus, max run each
random.seed(7); nulls=[]
for _ in range(20):
    ps=bits(random.getrandbits(160),160); m=0
    for cs in corp.values():
        for vs in variants(ps).values(): m=max(m,lcs_bits(vs,cs))
    nulls.append(m)
print('null max-run over corpus for random probes:',sorted(nulls))

print('\n=== filtered: probes seed/b/Gx/Gy vs corpus seeds, B, Gx, Gy and the extra constants ===')
rnd=[x for x in res if x[1]!='B163:n' and not any(k in x[2] for k in ('Order','Prime','Polynomial')) and not x[2].startswith('sect163r2')]
[print(x) for x in rnd[:20]]
best_seed=[x for x in rnd if x[1]=='B163:seed'][:8]; print('\nbest for the seed itself:'); [print(x) for x in best_seed]
