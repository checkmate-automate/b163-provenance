# Crypto++ 2.1 RandomPool, never seeded: pool=zeros(384), key=zeros(64). Stir(): twice {cipher=MDC<MD5>(key); CFB(cipher, IV=pool[-16:]); pool=CFB(pool); key=pool[:64]}
# MDC<MD5>: block <- MD5compress(state=block(LE words), msg=key(LE words)). On little-endian host CorrectEndianess is identity.
import struct,sys
S=[7,12,17,22]*4+[5,9,14,20]*4+[4,11,16,23]*4+[6,10,15,21]*4
import math
K=[int(abs(math.sin(i+1))*2**32)&0xffffffff for i in range(64)]
def rotl(x,n): return ((x<<n)|(x>>(32-n)))&0xffffffff
def md5c(state,msg):
    X=struct.unpack('<16I',msg); A,B,C,D=struct.unpack('<4I',state)
    a,b,c,d=A,B,C,D
    for i in range(64):
        if i<16: f=(b&c)|(~b&d); g=i
        elif i<32: f=(d&b)|(~d&c); g=(5*i+1)%16
        elif i<48: f=b^c^d; g=(3*i+5)%16
        else: f=c^(b|~d); g=(7*i)%16
        f&=0xffffffff
        a,d,c,b=d,c,b,(b+rotl((a+f+K[i]+X[g])&0xffffffff,S[i]))&0xffffffff
    return struct.pack('<4I',(A+a)&0xffffffff,(B+b)&0xffffffff,(C+c)&0xffffffff,(D+d)&0xffffffff)
def cfb(key,iv,data):
    out=bytearray(); reg=bytes(iv); buf=md5c(reg,key)
    for i in range(0,len(data),16):
        if i: buf=md5c(reg,key)
        blk=data[i:i+16]; o=bytes(x^y for x,y in zip(buf,blk)); out+=o; reg=o  # FBS=16: reg <- ciphertext
    return bytes(out)
def stir(pool,key):
    for _ in range(2):
        pool=cfb(key,pool[-16:],pool); key=pool[:64]
    return pool,key
pool=bytes(384); key=bytes(64)
pool,key=stir(pool,key)
print("unseeded RandomPool bytes 16..63:",pool[16:64].hex().upper())
T={'B163':'85E25BFE5C86226CDB12016F7553F9D0E693A268','SEED':'D5014E4B60EF2BA8B6211B4062BA3224E0427DD3','XKEY':'BD029BBE7F51960BCF9EDB2B61F06F0FEB5A38B6'}
# gather several stirs (getPos restarts at 16 after each stir, bytes 16..383 consumed)
stream=b''
p,k=bytes(384),bytes(64)
for s in range(4):
    p,k=stir(p,k); stream+=p[16:]
best=0
for n,h in T.items():
    for tgt in (bytes.fromhex(h),bytes.fromhex(h)[::-1]):
        for L in range(20,2,-1):
            for off in range(0,21-L):
                if tgt[off:off+L] in stream: best=max(best,L); 
                if L>=4 and tgt[off:off+L] in stream: print("match",n,L,"bytes"); break
            else: continue
            break
print("longest byte-substring of any target in 4 stirs of unseeded pool:",best,"(chance level ~3)")
