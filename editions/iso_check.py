# Independent check of the X9.62-basis row: build every field isomorphism GF(2)[x]/(F1) -> GF(2)[x]/(F2)
# from the roots of F1 in the second field (163 Frobenius conjugates), without using any curve value,
# and ask which of them carry the P1363 (b, Gx, Gy) to the X9.62-basis (b, Gx, Gy) quoted on 24 Jul 1999.
import cypari2
pari=cypari2.Pari(); pari.allocatemem(2**28)
h=lambda s:int(s.replace(' ',''),16)
F1=(1<<163)|0xC9; F2=(1<<163)|0x107
def poly(v,var): return pari('Mod(1,2)*(%s)'%'+'.join('%s^%d'%(var,i) for i in range(v.bit_length()) if v>>i&1))
# field K2 = GF(2)[t]/(F2); element representation t^i <-> bit i
t=pari('t'); f2=poly(F2,'t')
def toint(e):
    L=pari.lift(e); return sum(1<<i for i in range(163) if int(pari.polcoef(L,i))%2)
f1x=poly(F1,'x')
# roots of F1 over K2: factor F1 over the extension with factormod using the field generator
roots=pari('lift(factorff(%s, 2, %s))'%(str(f1x),str(poly(F2,'t'))))  # linear factors x + r
rs=[]
for i in range(int(pari.matsize(roots)[0])):
    fac=roots[i,0]
    if int(pari.poldegree(fac))==1: rs.append(pari('Mod(-polcoef(%s,0), %s)'%(str(fac),str(f2))))
print('roots of F1 in GF(2)[t]/(F2):',len(rs))
def mk(f):
    M=f.bit_length()-1
    def mul(a,b):
        r=0
        while b:
            if b&1: r^=a
            b>>=1; a<<=1
            if a>>M&1: a^=f
        return r
    return mul
m2=mk(F2)
def phi_of(r):
    r=toint(r); pw=[1]
    for i in range(1,163): pw.append(m2(pw[-1],r))
    def phi(v):
        s=0
        for i in range(163):
            if v>>i&1: s^=pw[i]
        return s
    return phi
b1=h('2 0a601907 b8c953ca 1481eb10 512f7874 4a3205fd'); b2=h('7 91acdbfe b7a7209a 532c75c2 6609cfb1 37f4e3f2')
G1=(h('3 f0eba162 86a2d57e a0991168 d4994637 e8343e36'),h('0 d51fbc6c 71a0094f a2cdd545 b11c5c0c 797324f1'))
G2=(h('2 5df140c9 7162c9c9 bb4579cf 45851102 61346995'),h('5 508c4662 3d33aa37 9fa5ece8 f893a1f7 f0e90717'))
nb=0; ng=0; nboth=0
for r in rs:
    phi=phi_of(r)
    okb=phi(b1)==b2; okg=(phi(G1[0]),phi(G1[1]))==G2
    nb+=okb; ng+=okg; nboth+=(okb and okg)
print('isomorphisms mapping P1363 b -> X9.62-basis b:',nb,'of',len(rs))
print('isomorphisms mapping P1363 G -> X9.62-basis G:',ng,'of',len(rs))
print('isomorphisms doing both:',nboth,'of',len(rs))
print('exactly one isomorphism does both:', nboth==1)
