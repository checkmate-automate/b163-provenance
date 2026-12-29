M=163
def mk(f):
    def mul(a,b):
        r=0
        while b:
            if b&1: r^=a
            b>>=1; a<<=1
            if a>>M: a^=f
        return r
    return mul
F1=(1<<163)|0xC9; F2=(1<<163)|0x107; m1=mk(F1); m2=mk(F2)
h=lambda s:int(s.replace(' ',''),16)
b1=h('2 0a601907 b8c953ca 1481eb10 512f7874 4a3205fd'); b2=h('7 91acdbfe b7a7209a 532c75c2 6609cfb1 37f4e3f2')
# isomorphism phi: F1 -> F2 with phi(b1)=b2, built from the power basis of b
p1=[1]; p2=[1]
for i in range(1,M): p1.append(m1(p1[-1],b1)); p2.append(m2(p2[-1],b2))
piv={}
for i,v in enumerate(p1):
    tag=1<<i
    while v:
        k=v.bit_length()-1
        if k not in piv: piv[k]=(v,tag); break
        w,t=piv[k]; v^=w; tag^=t
    else: raise SystemExit('b does not generate the field')
def phi(e):
    tag=0
    while e:
        w,t=piv[e.bit_length()-1]; e^=w; tag^=t
    out=0;i=0
    while tag:
        if tag&1: out^=p2[i]
        tag>>=1;i+=1
    return out
def oncurve(x,y,a,b,mul): return mul(y,y)^mul(x,y)==mul(mul(x,x),x)^mul(a,mul(x,x))^b
# final (16 July 1999 PDF) values, P1363 polynomial basis
B_G=(h('3 f0eba162 86a2d57e a0991168 d4994637 e8343e36'),h('0 d51fbc6c 71a0094f a2cdd545 b11c5c0c 797324f1'))
K_G=(h('2 fe13c053 7bbc11ac aa07d793 de4e6d5e 5c94eee8'),h('2 89070fb0 5d38ff58 321f2e80 0536d538 ccdaa3d9'))
# values in the sci.crypt post of 23-24 July 1999
gB=(h('2 5df140c9 7162c9c9 bb4579cf 45851102 61346995'),h('5 508c4662 3d33aa37 9fa5ece8 f893a1f7 f0e90717'))
gK=(h('7 fde7c498 55ceb00d bd1a0103 1b46ea59 572fa7c2'),h('3 cc314ada 05d68f5b c68a03fa 2a515326 76976740'))
print('phi is a field map (phi(x*y)=phi(x)phi(y) spot check):',phi(m1(B_G[0],K_G[1]))==m2(phi(B_G[0]),phi(K_G[1])))
print('B-163: post X9.62 point on curve (X9.62 poly):',oncurve(gB[0],gB[1],1,b2,m2))
print('B-163: post X9.62 point == final point converted:',(phi(B_G[0]),phi(B_G[1]))==gB, '| same x:',phi(B_G[0])==gB[0])
print('K-163: final point on curve (P1363 poly):',oncurve(K_G[0],K_G[1],1,1,m1))
for nm,f,mul in (('X9.62 poly 0x107',F2,m2),('P1363 poly 0xC9',F1,m1)):
    print('K-163: post point on K-163 in',nm,':',oncurve(gK[0],gK[1],1,1,mul))
print('K-163: post point == final point converted to X9.62 poly:',(phi(K_G[0]),phi(K_G[1]))==gK,'| same x:',phi(K_G[0])==gK[0])
print('   final K-163 G in X9.62 poly would be: %x , %x'%(phi(K_G[0]),phi(K_G[1])))
# Frobenius conjugates: Koblitz curve is defined over GF(2), so every conjugate isomorphism also maps the curve to itself
x,y=phi(K_G[0]),phi(K_G[1]); hit=None
for i in range(M):
    if (x,y)==gK or (x,y^x)==gK: hit=i; break
    x=m2(x,x); y=m2(y,y)
print('K-163: post point is a Frobenius conjugate (or negative) of the final point: ',hit)
