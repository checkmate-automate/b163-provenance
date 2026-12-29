# Human-randomness signatures: compare the three unexplained NSA values with machine-made seeds (lrand48, per Anthropic)
# and with a Monte-Carlo baseline of uniform 160-bit values.
import random, statistics as st
machine={'B233':'74d59ff07f6b413d0ea14b344b20a2db049b50c3','B283':'77e2b07370eb0f832a6dd5b62dfc88cd06bb84be','B409':'4099b5a457f9d69f79213d094c4bcd4d4262210b','B571':'2aa058f73a0e33ab486b0f610410c53a7f132310',
 'P192':'3045ae6fc8422f64ed579528d38120eae12196d5','P224':'bd71344799d5c7fcdc45b59fa3b9ab8f6a948bc5','P256':'c49d360886e704936a6678e1139d26b7819f7e90','P384':'a335926aa319a27a1d00896a6773a4827acdac73','P521':'d09e8800291cb85396cc6717393284aaa0da64ba',
 'prime192v2':'31a92ee2029fd10d901b113e990710f0d21ac6b6','prime192v3':'c469684435deb378c4b65ca9591e2a5763059a2e','prime239v1':'e43bb460f0b80cc0c0b075798e948060f8321b7d','prime239v2':'e8b4011604095303ca3b8099982be09fcb9ae616','prime239v3':'7d7374168ffe3471b60a857686a19475d3bfa2ff'}
unexpl={'B163':'85e25bfe5c86226cdb12016f7553f9d0e693a268','SEED':'d5014e4b60ef2ba8b6211b4062ba3224e0427dd3','XKEY':'bd029bbe7f51960bcf9edb2b61f06f0feb5a38b6'}
def feats(h):
    n=[int(c,16) for c in h]
    rep=sum(a==b for a,b in zip(n,n[1:]))                      # adjacent equal nibbles (exp 39/16=2.44)
    hilo=sum((a>=8)!=(b>=8) for a,b in zip(n,n[1:]))           # high/low alternation at nibble level (exp 19.5)
    letters=sum(x>=10 for x in n)                              # exp 15
    distinct=len(set(n))                                       # exp ~14.6
    words=[int(h[8*i:8*i+8],16) for i in range(5)]
    signalt=all(((words[i]>>31)!=(words[i+1]>>31)) for i in range(4))
    bytealt=sum((int(h[2*i:2*i+2],16)>=128)!=(int(h[2*i+2:2*i+4],16)>=128) for i in range(19))  # exp 9.5
    return dict(rep=rep,hilo=hilo,letters=letters,distinct=distinct,signalt=signalt,bytealt=bytealt)
random.seed(1); base=[feats('%040x'%random.getrandbits(160)) for _ in range(100000)]
def pct(key,val,high=True):
    xs=[b[key] for b in base]; return sum(x>=val for x in xs)/len(xs) if high else sum(x<=val for x in xs)/len(xs)
print('feature            B163  SEED  XKEY | machine mean (14) | uniform mean')
for key in ('rep','hilo','letters','distinct','bytealt','signalt'):
    u=[feats(v) for v in unexpl.values()]; m=[feats(v)[key] for v in machine.values()]
    print('%-18s %5s %5s %5s | %6.2f | %6.2f'%(key,u[0][key],u[1][key],u[2][key],st.mean(float(x) for x in m),st.mean(float(b[key]) for b in base)))
for n,v in unexpl.items():
    f=feats(v); print(n,'p(rep<=%d)=%.2f p(hilo>=%d)=%.2f p(bytealt>=%d)=%.2f'%(f['rep'],pct('rep',f['rep'],False),f['hilo'],pct('hilo',f['hilo']),f['bytealt'],pct('bytealt',f['bytealt'])))
print('P(all three sign-alternate -+-+-) uniform = 2^-15 = %.1e; machine seeds sign-alternating:'%(2**-15),[k for k,v in machine.items() if feats(v)['signalt']])
