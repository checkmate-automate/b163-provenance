import hashlib,csv,random
from pathlib import Path
D=Path(__file__).resolve().parent
# FIPS 186-4 Appendix D.10, p.113: top row of each matrix.
rows={
163:'7 15169c10 9c612e39 0d347c74 8342bcd3 b02a0bef',
233:'149 9e398ac5 d79e3685 59b35ca4 9bb7305d a6c0390b cf9e2300 253203c9',
283:'31e0ed7 91c3282d c5624a72 0818049d 053e8c7a b8663792 bc1d792e ba9867fc 7b317a99',
409:'0dfa06b e206aa97 b7a41fff b9b0c55f 8f048062 fbe8381b 4248adf9 2912ccc8 e3f91a24 e1cfb395 0532b988 971c2304 2e85708d',
571:'452186b bf5840a0 bcf8c9f0 2a54efa0 4e813b43 c3d41496 06c4d27b 487bf107 393c8907 f79d9778 beb35ee8 7467d328 8274caeb da6ce05a eb4ca5cf 3c3044bd 4372232f 2c1a27c4'}
def h(s):return int(s.replace(' ',''),16)
def gf_mul(a,b,f):
    out=0;m=f.bit_length()-1
    while b:
        if b&1:out^=a
        b>>=1;a<<=1
        if a>>m:a^=f
    return out
def expand(seed,m):
    s=int(seed,16); n=(m+159)//160
    v=int.from_bytes(b''.join(hashlib.sha1(((s+i)%(1<<160)).to_bytes(20,'big')).digest() for i in range(n)),'big')
    return v&((1<<m)-1)
def matrix(m,f):
    r=[h(rows[m])];assert r[0].bit_length()<=m
    for _ in range(m-1):r.append(gf_mul(r[-1],r[-1],f))
    assert gf_mul(r[-1],r[-1],f)==r[0]
    return r
def convert(x,r):
    out=0
    for i,v in enumerate(reversed(r)):
        if (x>>i)&1:out^=v
    return out
def inverse(r):
    piv={};m=len(r)
    for i,v in enumerate(r):
        tag=1<<(m-1-i)
        while v:
            k=v.bit_length()-1
            if k not in piv:piv[k]=(v,tag);break
            w,t=piv[k];v^=w;tag^=t
        else:raise ValueError('singular')
    def inv(v):
        out=0
        while v:
            w,t=piv[v.bit_length()-1];v^=w;out^=t
        return out
    return inv
if __name__=='__main__':
    inp=list(csv.DictReader((D/'inputs.csv').open())); result=[];rng=random.Random(20261223)
    for row in inp:
        m=int(row['m']);f=h(row['polynomial']);b=h(row['b']);x=expand(row['seed'],m);r=matrix(m,f);inv=inverse(r);y=convert(x,r)
        assert convert((1<<m)-1,r)==1
        # Every basis vector round trips, plus independent random squaring compatibility.
        assert all(inv(convert(1<<i,r))==1<<i for i in range(m))
        for _ in range(100):
            v=rng.getrandbits(m);squared=((v>>1)|((v&1)<<(m-1)))
            assert convert(squared,r)==gf_mul(convert(v,r),convert(v,r),f)
            assert inv(convert(v,r))==v
        result.append(dict(curve=row['curve'],m=m,seed=row['seed'],hash_normal=hex(x),published_polynomial=hex(b),converted_polynomial=hex(y),inverse_normal=hex(inv(b)),direct_match=x==b,converted_match=y==b,inverse_match=inv(b)==x,matrix_rank=m,roundtrip_basis_vectors=m,random_controls=100))
        print(row['curve'], 'direct',x==b,'converted',y==b,'inverse',inv(b)==x)
    # Independent known normal/polynomial coordinates from FIPS 186-4 D.1.3.1.1–2.
    f=h(inp[0]['polynomial']);r=matrix(163,f)
    controls=[('K163 Gx','05679b353caa46825fea2d3713ba450da0c2a4541','2fe13c0537bbc11acaa07d793de4e6d5e5c94eee8'),('K163 Gy','235b7c6710050689906bac3d9dec76a835591edb2','289070fb05d38ff58321f2e800536d538ccdaa3d9'),('B163 Gx','0311103c17167564ace77ccb09c681f886ba54ee8','3f0eba16286a2d57ea0991168d4994637e8343e36'),('B163 Gy','333ac13c6447f2e67613bf7009daf98c87bb50c7f','0d51fbc6c71a0094fa2cdd545b11c5c0c797324f1')]
    for label,nb,pb in controls:assert convert(h(nb),r)==h(pb),label
    print('published coordinate controls: 4/4')
    with (D/'results.csv').open('w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=result[0]);w.writeheader();w.writerows(result)
