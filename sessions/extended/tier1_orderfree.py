# Tier 1: order-free features of the lrand48 candidate streams, far past the accepted index; compares the four rejected
# valid candidates and the five accepted against the population of residue candidates.
import hashlib,sys,json,collections
A,C,M=0x5DEECE66D,0xB,1<<48
S={'p192':((1<<192)-(1<<64)-1,863966734,139,'3045ae6fc8422f64ed579528d38120eae12196d5'),
   'p224':((1<<224)-(1<<96)+1,891607927,7026,'bd71344799d5c7fcdc45b59fa3b9ab8f6a948bc5'),
   'p256':((1<<256)-(1<<224)+(1<<192)+(1<<96)-1,871696354,1842,'c49d360886e704936a6678e1139d26b7819f7e90'),
   'p384':((1<<384)-(1<<128)-(1<<96)+(1<<32)-1,872952608,2688,'a335926aa319a27a1d00896a6773a4827acdac73'),
   'p521':((1<<521)-1,871002724,1136,'d09e8800291cb85396cc6717393284aaa0da64ba')}
REJ={'p224':{777,1485,5736},'p256':{876}}
def stream(t):
    x=((t&0xffffffff)<<16)|0x330E
    while True:
        x=(A*x+C)%M; yield (x>>17)>>23
def expand(sb,p):
    L=p.bit_length(); s=(L-1)//160; h=L-160*s-1
    c0=int.from_bytes(hashlib.sha1(sb.to_bytes(20,'big')).digest(),'big'); out=c0&((1<<h)-1)
    for i in range(1,s+1): out=(out<<160)|int.from_bytes(hashlib.sha1(((sb+i)%(1<<160)).to_bytes(20,'big')).digest(),'big')
    return out
def sqrtmod(r,p):
    if p%4==3: return pow(r,(p+1)//4,p)
    import sympy; return int(sympy.sqrt_mod(r,p))
N=int(sys.argv[1])
report={}
for name,(p,t,acc,target) in S.items():
    g=stream(t); feats=collections.defaultdict(collections.Counter); special={}
    nres=0
    for k in range(1,N+1):
        sb=int.from_bytes(bytes(next(g) for _ in range(20)),'big')
        c=expand(sb,p)
        if c==0: feats['c0'][1]+=1; continue
        r=(-27*pow(c,-1,p))%p
        if pow(r,(p-1)//2,p)!=1: continue
        nres+=1
        b=sqrtmod(r,p); nb=p-b
        f={'b<p/2':b<p//2,'b_odd':b&1,'b_top_byte_zero':(b>>(p.bit_length()-8))==0,'c_top_bit':(c>>(p.bit_length()-2))&1,
           'b_mod3':b%3,'b_mod5':b%5,'hw(b)_bucket':bin(b).count('1')*8//p.bit_length(),
           'r<p/2':r<p//2,'sha1_first_byte_msb':int.from_bytes(hashlib.sha1(sb.to_bytes(20,'big')).digest()[:1],'big')>>7,
           'seed_has_zero_byte':any(((sb>>(8*i))&0xff)==0 for i in range(20)),'seed_top_byte':sb>>152,
           'disc_zero':(4*(-3)**3+27*b*b)%p==0,'k_mod2':k%2,'k_mod3':k%3,'k_mod4':k%4}
        for kk,v in f.items(): feats[kk][v]+=1
        if k==acc or k in REJ.get(name,()): special[k]=dict(f,role='ACCEPT' if k==acc else 'REJECT',seed='%040x'%sb)
    assert '%040x'%int(special[acc]['seed'],16)==target
    report[name]={'N':N,'residue_candidates':nres,'pop':{kk:dict(v) for kk,v in feats.items()},'special':special}
    print(name,'residue candidates',nres,flush=True)
json.dump(report,open('t1_%d.json'%N,'w'),indent=0,default=str)
# analysis: for every feature, value shared by all rejects? value of accepted? population frequency
pop=collections.defaultdict(collections.Counter); specials=[]
for name,r in report.items():
    for kk,v in r['pop'].items():
        for val,cnt in v.items(): pop[kk][val]+=cnt
    specials+=list(r['special'].values())
rej=[s for s in specials if s['role']=='REJECT']; acc=[s for s in specials if s['role']=='ACCEPT']
print('\nfeature | reject values | accept values | population freq of the reject value(s)')
for kk in pop:
    rv=[str(s[kk]) for s in rej]; av=[str(s[kk]) for s in acc]; tot=sum(pop[kk].values())
    freq={val:'%.3f'%(pop[kk][val]/tot) for val in set(rv)|set(av)} if tot else {}
    flag=' <== separates' if set(rv).isdisjoint(set(av)) else ''
    print('%-20s rej=%-22s acc=%-26s pop=%s%s'%(kk,','.join(rv),','.join(av),freq,flag))
