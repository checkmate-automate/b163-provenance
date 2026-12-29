# "Same program, then something happened": transcription errors and offsets on the prime (byte) pipeline.
import itertools, random
import lcgscan as L
from gaps import solve_pos
B163=int(L.SEEDS['B-163'],16)
def bytes_of(v): return [(v>>(8*(19-i)))&0xff for i in range(20)]
def try_known(bs, known):          # bs: 20 byte values; known: indices treated as reliable
    ys=[bs[i] for i in known]; pos=[i for i in known]
    base=pos[0]; pos=[p-base for p in pos]
    return solve_pos(ys,pos,8,40)
def report(tag,x): print('HIT',tag,hex(x))
# control: real P-192 seed with two bytes corrupted
ctl=bytes_of(int(L.SEEDS['P-192'],16)); ctl[3]^=0x5a; ctl[17]^=0x11
known=[i for i in range(20) if i not in (3,17)]
print('control (2 bad bytes):', try_known(ctl,known) is not None)
n=0
for nm in ('B-163',):
    bs=bytes_of(int(L.SEEDS[nm],16))
    # 1 unknown byte
    for i in range(20):
        n+=1; x=try_known(bs,[k for k in range(20) if k!=i])
        if x: report('%s byte %d wrong'%(nm,i),x)
    # 2 unknown bytes
    for i,j in itertools.combinations(range(20),2):
        n+=1; x=try_known(bs,[k for k in range(20) if k not in (i,j)])
        if x: report('%s bytes %d,%d wrong'%(nm,i,j),x)
    # 3 unknown bytes
    for c in itertools.combinations(range(20),3):
        n+=1; x=try_known(bs,[k for k in range(20) if k not in c])
        if x: report('%s bytes %s wrong'%(nm,c),x)
    # nibble inserted/deleted (string shifted by 4 bits from some position): realign and allow one unknown byte at each end
    h=L.SEEDS[nm]
    for p in range(41):
        for d in '0123456789abcdef':
            ins=h[:p]+d+h[p:]      # 41 digits: true seed might be first 40 or last 40
            for s in (ins[:40],ins[1:]):
                n+=1; x=try_known(bytes_of(int(s,16)),list(range(20)))
                if x: report('%s nibble inserted at %d'%(nm,p),x)
        if p<40:
            dele=h[:p]+h[p+1:]     # 39 digits: unknown nibble at either end
            for d in '0123456789abcdef':
                for s in (d+dele,dele+d):
                    n+=1; x=try_known(bytes_of(int(s,16)),list(range(20)))
                    if x: report('%s nibble deleted at %d'%(nm,p),x)
    # digit transpositions
    for p in range(39):
        s=list(h); s[p],s[p+1]=s[p+1],s[p]; n+=1
        x=try_known(bytes_of(int(''.join(s),16)),list(range(20)))
        if x: report('%s transposition at %d'%(nm,p),x)
    # additive offsets
    for k in range(1,2001):
        for v in (B163+k,B163-k):
            n+=1; x=try_known(bytes_of(v&((1<<160)-1)),list(range(20)))
            if x: report('%s offset %+d'%(nm,k if v>B163 else -k),x)
print('tests',n)
