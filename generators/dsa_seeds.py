import hashlib,struct
H=lambda s:int(s.replace(' ',''),16)
B163=H('85e25bfe 5c86226c db12016f 7553f9d0 e693a268')
targets={'seed':B163,'seed rev bytes':int.from_bytes(B163.to_bytes(20,'big')[::-1],'big'),
 'b':H('020a601907b8c953ca1481eb10512f78744a3205fd'),'gx':H('03f0eba16286a2d57ea0991168d4994637e8343e36'),'gy':H('00d51fbc6c71a0094fa2cdd545b11c5c0c797324f1')}
tset={v:k for k,v in targets.items()}
# FIPS 186 / 186-1 / 186-2 Appendix 5 example values
SEED=H('d5014e4b 60ef2ba8 b6211b40 62ba3224 e0427dd3'); counter=105
p=H('8df2a494 492276aa 3d25759b b06869cb eac0d83a fb8d0cf7 cbb8324f 0d7882e5 d0762fc5 b7210eaf c2e9adac 32ab7aac 49693dfb f83724c2 ec0736ee 31c80291')
q=H('c773218c 737ec8ee 993b4f2d ed30f48e dace915f')
g=H('626d0278 39ea0a13 413163a5 5b4cb500 299d5522 956cefcb 3bff10f3 99ce2c2e 71cb9de5 fa24babf 58e5b795 21925c9c c42e9f6f 464b088c c572af53 e6d78802')
x=H('2070b322 3dba372f de1c0ffc 7b2e3b49 8b260614'); k=H('358dad57 1462710f 50e254cf 1a376b2b deaadfbf')
y=H('19131871 d75b1612 a819f29d 78d1b0d7 346f7aa7 7bb62a85 9bfd6c56 75da9d21 2d3a36ef 1672ef66 0b8c7c25 5cc0ec74 858fba33 f44c0669 9630a76b 030ee333')
r=H('8bac1ab6 6410435c b7181f95 b16ab97c 92b341c0'); s=H('41e2345f 1f56df24 58f426d1 55b4ba2d b6dcd8c8')
XKEY=H('bd029bbe 7f51960b cf9edb2b 61f06f0f eb5a38b6')  # FIPS 186 App.3 example seed-key
vals={'SEED':SEED,'p':p,'q':q,'g':g,'x':x,'k':k,'y':y,'r':r,'s':s,'XKEY':XKEY,'counter':counter,'SEED+counter':SEED+counter}
def sha(b): return hashlib.sha1(b).digest()
def G_sha(t,c):  # FIPS 186 App 3.1 G with SHA-1 compression, t = 5 words, c 512-bit block
    import sys; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__file__),'..','generators'))
    return None
hits=[]
def chk(name,v):
    vv=v if isinstance(v,int) else int.from_bytes(v,'big')
    if vv in tset: hits.append((name,tset[vv]))
    lo=vv & ((1<<163)-1)
    if lo in tset and name: hits.append((name+' mod 2^163',tset[lo]))
import itertools
for n,v in vals.items():
    L=max(20,(v.bit_length()+7)//8); be=v.to_bytes(L,'big')
    forms={'be':be,'le':be[::-1],'hex':('%x'%v).encode(),'HEX':('%X'%v).encode(),'dec':str(v).encode(),'hex0':('%0*x'%(2*L,v)).encode()}
    for fn,fb in forms.items():
        chk(f'sha1({n} {fn})',sha(fb)); chk(f'sha1(sha1({n} {fn}))',sha(sha(fb)))
        chk(f'ripemd({n} {fn})',hashlib.new('ripemd160',fb).digest()) if 'ripemd160' in hashlib.algorithms_available else None
        chk(f'sha256({n} {fn})[:20]',hashlib.sha256(fb).digest()[:20])
        chk(f'sha1({n} {fn}) xor',int.from_bytes(sha(fb),'big')^B163) if False else None
    # FIPS 186 Appendix 2.2 style: SHA(SEED + offset + j) mod 2^160 for offsets to 2^20, and the XOR-U step
    if n in ('SEED','q','x','k','XKEY'):
        for off in range(0,1<<20):
            u=int.from_bytes(sha(((v+off)%(1<<160)).to_bytes(20,'big')),'big')
            if u in tset or (u^(1<<159)|1) in tset or (u & ((1<<163)-1)) in tset: hits.append((f'sha1({n}+{off})',''))
            if off<4096:
                u2=u^int.from_bytes(sha(((v+off+1)%(1<<160)).to_bytes(20,'big')),'big')
                if u2 in tset or (u2|(1<<159)|1) in tset: hits.append((f'U xor at {n}+{off}',''))
print('hits:',hits)
# also: is B-163 seed itself a valid FIPS 186 DSA SEED? i.e. does SEED=B163 produce a prime q for small counters (any 160-bit value does with prob ~1/110 per step; report whether q is prime at step 0 and the first counter yielding a 512..1024-bit p)
import sympy
U=int.from_bytes(sha(B163.to_bytes(20,'big')),'big')^int.from_bytes(sha(((B163+1)%(1<<160)).to_bytes(20,'big')),'big')
qq=U|(1<<159)|1
print('B-163 seed as DSA SEED: q prime at step 0?',sympy.isprime(qq), 'q=%040x'%qq)
