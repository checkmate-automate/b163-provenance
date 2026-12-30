# Crypto++ 4.0 RandomPool (MDC<SHA>): unseeded stream. Block 20 bytes, key 64 bytes, BE word order; CFB with FBS=20.
import struct
def rotl(x,n): return ((x<<n)|(x>>(32-n)))&0xffffffff
def sha1c(state,msg):
    w=list(struct.unpack('>16I',msg))
    for i in range(16,80): w.append(rotl(w[i-3]^w[i-8]^w[i-14]^w[i-16],1))
    a,b,c,d,e=struct.unpack('>5I',state); A,B,C,D,E=a,b,c,d,e
    for i in range(80):
        if i<20: f=(b&c)|(~b&d); k=0x5A827999
        elif i<40: f=b^c^d; k=0x6ED9EBA1
        elif i<60: f=(b&c)|(b&d)|(c&d); k=0x8F1BBCDC
        else: f=b^c^d; k=0xCA62C1D6
        t=(rotl(a,5)+(f&0xffffffff)+e+k+w[i])&0xffffffff
        a,b,c,d,e=t,a,rotl(b,30),c,d
    return struct.pack('>5I',(A+a)&0xffffffff,(B+b)&0xffffffff,(C+c)&0xffffffff,(D+d)&0xffffffff,(E+e)&0xffffffff)
import hashlib
assert sha1c(struct.pack('>5I',0x67452301,0xEFCDAB89,0x98BADCFE,0x10325476,0xC3D2E1F0), b'\x80'+bytes(63))==hashlib.sha1(b'').digest()
def cfb(key,iv,data):
    out=bytearray(); reg=bytes(iv); buf=sha1c(reg,key)
    for i in range(0,len(data),20):
        if i: buf=sha1c(reg,key)
        blk=data[i:i+20]; o=bytes(x^y for x,y in zip(buf,blk)); out+=o; reg=o
    return bytes(out)
def stir(pool,key):
    for _ in range(2):
        pool=cfb(key,pool[-20:],pool); key=pool[:64]
    return pool,key
T={'B163':'85E25BFE5C86226CDB12016F7553F9D0E693A268','SEED':'D5014E4B60EF2BA8B6211B4062BA3224E0427DD3','XKEY':'BD029BBE7F51960BCF9EDB2B61F06F0FEB5A38B6'}
# 384 is not a multiple of 20: last partial block handled by CFB over 4 bytes (Crypto++ processes byte-wise, same result)
p,k=bytes(384),bytes(64); stream=b''
for s in range(4): p,k=stir(p,k); stream+=p[64:]
print('unseeded 4.0 pool bytes 64..95:',stream[:32].hex().upper())
best=0
for n,h in T.items():
    for tgt in (bytes.fromhex(h),bytes.fromhex(h)[::-1]):
        for L in range(20,2,-1):
            if any(tgt[o:o+L] in stream for o in range(21-L)): best=max(best,L); break
print('longest common byte substring vs targets:',best)
