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
