import subprocess,re
M=163
exec(open('props.py').read().split('q=1<<M')[0])  # reuse helpers
def dbl(x,y,a,mul):
    l=x^mul(y,inv(x,mul)); x3=mul(l,l)^l^a; y3=mul(x,x)^mul(l^1,x3); return x3,y3
for nm in ['c2pnb163v2','c2pnb163v3','sect163r2','sect163k1','c2pnb163v1']:
    d=grab(nm); f=int(d['Polynomial'],16); mul=mk(f)
    a=int(d['A'],16) if isinstance(d['A'],str) else d['A']
    g=d['Generator (uncompressed)'][2:]; L=len(g)//2; gx=int(g[:L],16); gy=int(g[L:],16)
    c=gx^a; l0=halftr(c,mul); ok=(mul(l0,l0)^l0==c)
    print(nm,'halftrace ok',ok,'Gx=%x'%gx)
    for l in (l0,l0^1):
        xp=sqrt(gy^mul(gx,l^1),mul); yp=mul(xp,l^xp)   # y = x(lambda + x)
        x2,y2=dbl(xp,yp,a,mul)
        print('   half x=%x  doubles to G: %s'%(xp, (x2,y2)==(gx,gy)))
