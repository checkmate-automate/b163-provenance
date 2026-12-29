import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..')); from prefix_lattice import solve
M=(1<<31)-1; S=bytes.fromhex('85e25bfe5c86226cdb12016f7553f9d0e693a268')
rb=lambda x:int('{:08b}'.format(x)[::-1],2)
V={'seed':S,'byterev':S[::-1],'bitrev':bytes(rb(x) for x in S[::-1]),'bitsinbytes':bytes(rb(x) for x in S),'nibble':bytes(((x<<4)&0xf0)|(x>>4) for x in S)}
AS=[16807,48271,69621,40692,630360016,742938285,950706376,1226874159,62089911,1343714438]
def stream(a,x0,n):
    x=x0; o=[]
    for _ in range(n): x=(x*a)%M; o.append(x)
    return o
def check(chunks,w,shift,a):
    r=solve(chunks,w,shift,a,0,M)
    if r is None: return None
    # verify by regeneration from recovered state (solve returns x0 or list?)
    return r
# controls
ctrl=stream(16807,987654321,8)
assert check([x>>23 for x in ctrl[:8]],8,23,16807) is not None, 'control top-byte failed'
assert check([x>>15 for x in ctrl[:8]],16,15,16807) is not None, 'control top-16 failed'
print('controls ok')
hits=[]
for a in AS:
    for name,v in V.items():
        # top byte of 18 consecutive outputs (18-byte window => first 18 bytes)
        for off in range(0,3):
            if check(list(v[off:off+15]),8,23,a) is not None: hits.append((a,name,'top8',off))
            hw=[(v[i]<<8)|v[i+1] for i in range(off,off+14,2)]
            if check(hw,16,15,a) is not None: hits.append((a,name,'top16',off))
            if check(hw,16,0,a) is not None: hits.append((a,name,'low16',off))
print('Park-Miller lattice hits:',hits)
