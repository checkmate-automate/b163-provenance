import importlib.util
sp=importlib.util.spec_from_file_location('aud',__import__('os').path.join(__import__('os').path.dirname(__file__),'..','common','audit.py')); aud=importlib.util.module_from_spec(sp); sp.loader.exec_module(aud)
M=163; F1=(1<<163)|0xC9; F2=(1<<163)|0x107
mul1=lambda a,b: aud.gf_mul(a,b,F1); mul2=lambda a,b: aud.gf_mul(a,b,F2)
h=lambda s:int(s.replace(' ',''),16)
def on(x,y,mul,a=1,b=1): return mul(y,y)^mul(x,y)==mul(mul(x,x),x)^mul(a,mul(x,x))^b
gK=(h('7 fde7c498 55ceb00d bd1a0103 1b46ea59 572fa7c2'),h('3 cc314ada 05d68f5b c68a03fa 2a515326 76976740'))
K_final_poly=(h('2 fe13c053 7bbc11ac aa07d793 de4e6d5e 5c94eee8'),h('2 89070fb0 5d38ff58 321f2e80 0536d538 ccdaa3d9'))
r=aud.matrix(163,F1); tonb=aud.inverse(r)
rev=lambda v:int(format(v,'0163b')[::-1],2)
print('final K-163 G in normal basis:',hex(tonb(K_final_poly[0])),hex(tonb(K_final_poly[1])))
for label,x,y in (('as normal basis (FIPS convention)',aud.convert(gK[0],r),aud.convert(gK[1],r)),
                  ('as normal basis, bit order reversed',aud.convert(rev(gK[0]),r),aud.convert(rev(gK[1]),r))):
    print(label,'-> polynomial:',hex(x),hex(y)); print('   on K-163:',on(x,y,mul1),' equals final G:',(x,y)==K_final_poly,' same x:',x==K_final_poly[0])
    if on(x,y,mul1):
        # is it a Frobenius conjugate / negative / small multiple of the final G ?
        X,Y=K_final_poly;hit=None
        for i in range(M):
            if (X,Y)==(x,y) or (X,Y^X)==(x,y): hit=i;break
            X=mul1(X,X);Y=mul1(Y,Y)
        print('   Frobenius conjugate or negative of final G:',hit)
        def tr(a):
            t=0
            for _ in range(M): t^=a; a=mul1(a,a)
            return t
        print('   Tr(x) =',tr(x),'(1 means in the prime-order subgroup for a=1)')
        # half-points of this candidate: any small x?
        def htr(a):
            t=a
            for _ in range((M-1)//2): t=mul1(mul1(t,t),mul1(t,t))^a
            return t
        def sqrt(a):
            for _ in range(M-1): a=mul1(a,a)
            return a
        if tr(x^1)==0:
            lam=htr(x^1); hx=[sqrt(y^mul1(x,lam^1)),sqrt(y^mul1(x,lam))]
            print('   half-point x values: %041x / %041x'%tuple(hx), ' bit lengths',[v.bit_length() for v in hx])
