import sys,os,csv,hashlib,itertools,subprocess,re; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','common')); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..')); 
import audit; from lib import grab,F,ys,smul
from prefix_lattice import solve
A,C,M=0x5DEECE66D,0xB,1<<48
S0=int('85e25bfe5c86226cdb12016f7553f9d0e693a268',16); SB=S0.to_bytes(20,'big')
f163=(1<<163)|0xC9; R=audit.matrix(163,f163); inv=audit.inverse(R)
def fp(name,v,nbytes=20):
    bs=v.to_bytes(nbytes,'big'); ws=[int.from_bytes(bs[i:i+4],'big') for i in range(0,nbytes-3,4)]
    tops=''.join(str(w>>31) for w in ws[-5:]); zeros=sum(1 for x in bs if x==0)
    l31=solve([w&0x7fffffff for w in ws[-5:]],31,17,A,C,M) if all(w>>31==0 for w in ws[-5:]) else None
    l8a=solve(list(bs[:16]),8,40,A,C,M); l8b=solve(list(bs[-16:]),8,40,A,C,M)
    print('  %-22s topbits=%s zeros=%d bits=%d lrand48-lattice: words=%s bytes-prefix=%s bytes-suffix=%s'%(name,tops,zeros,v.bit_length(),l31 is not None,l8a is not None,l8b is not None))
print('item 2: the seed through a basis conversion')
fp('seed as NB -> poly',audit.convert(S0,R),21); fp('seed as poly -> NB',inv(S0),21)
fp('seed<<3 as NB -> poly',audit.convert(S0<<3,R),21); fp('seed<<3 as poly -> NB',inv(S0<<3),21)
print('item 8: combinations of sibling seeds and K-163 values')
sib={'B-233':'74D59FF07F6B413D0EA14B344B20A2DB049B50C3','B-283':'77E2B07370EB0F832A6DD5B62DFC88CD06BB84BE','B-409':'4099B5A457F9D69F79213D094C4BCD4D4262210B','B-571':'2AA058F73A0E33AB486B0F610410C53A7F132310','P-192':'3045AE6FC8422F64ED579528D38120EAE12196D5','P-224':'BD71344799D5C7FCDC45B59FA3B9AB8F6A948BC5','P-256':'C49D360886E704936A6678E1139D26B7819F7E90','P-384':'A335926AA319A27A1D00896A6773A4827ACDAC73','P-521':'D09E8800291CB85396CC6717393284AAA0DA64BA'}
vals={k:bytes.fromhex(v) for k,v in sib.items()}
k163=grab('sect163k1'); vals['K163-Gx']=k163['gx'].to_bytes(21,'big'); vals['K163-Gy']=k163['gy'].to_bytes(21,'big'); vals['K163-n']=k163['n'].to_bytes(21,'big')
vals['June-K163-Gx']=(0x7fde7c49855ceb00dbd1a01031b46ea59572fa7c2).to_bytes(21,'big')
tg=[SB,SB[::-1]]; n=0; hits=[]
def chk(b,label):
    global n
    for h in (hashlib.sha1(b).digest(),hashlib.new('ripemd160',b).digest(),hashlib.sha1(hashlib.sha1(b).digest()).digest()):
        n+=1
        for t in tg:
            if h[:18]==t[:18] or h[2:]==t[2:]: hits.append((label,h.hex()))
    if b[:18]==SB[:18] and len(b)==20: hits.append((label,'direct'))
names=list(vals)
for r in range(1,5):
    for combo in itertools.permutations(names,r):
        bs=[vals[x] for x in combo]; chk(b''.join(bs),'cat:'+'+'.join(combo)); chk(b''.join(x.hex().encode() for x in bs),'cathex:'+'+'.join(combo))
        if r>=2:
            L=max(len(x) for x in bs); xo=0; sm=0
            for x in bs: xo^=int.from_bytes(x,'big'); sm+=int.from_bytes(x,'big')
            chk(xo.to_bytes(21,'big')[-20:],'xor:'+'+'.join(combo)); chk((sm%(1<<160)).to_bytes(20,'big'),'sum:'+'+'.join(combo))
print('  combinations hashed:',n,'hits:',hits)
