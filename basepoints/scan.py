import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common'))
import sys,json,time,cypari2
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__file__),'..','common')); from lib import grab
pari=cypari2.Pari(); pari.allocatemem(2*10**9)
allnames=[l.strip() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common','bincurves.txt')) if l.strip()]
K=int(sys.argv[1]); names=sys.argv[2].split(',') if len(sys.argv)>2 else allnames
import os
out={}
t0=time.time()
for nm in names:
    c=grab(nm); M=c['M']
    pari('f=Pol(binary(%d))*Mod(1,2); g=ffgen(f,\'g)'%c['f'])
    pari('E=ellinit([1,subst(Pol(binary(%d))*Mod(1,2),x,g),0,0,subst(Pol(binary(%d))*Mod(1,2),x,g)])'%(c['a'],c['b']))
    pari('G=[subst(Pol(binary(%d))*Mod(1,2),x,g),subst(Pol(binary(%d))*Mod(1,2),x,g)]'%(c['gx'],c['gy']))
    pari('n=%d'%c['n'])
    assert pari('ellisoncurve(E,G)') and pari('ellmul(E,G,n)==[0]')
    # all k*G (k<=K) and all G/k (k<=K): x coords as integers; and both halves (full torsion preimages) via division
    pari('xi(P)=if(P==[0],-1,fromdigits(Vec(lift(P[1].pol)),2))')
    mult=[int(v) for v in pari('vector(%d,k,xi(ellmul(E,G,k)))'%K)]
    div=[int(v) for v in pari('vector(%d,k,xi(ellmul(E,G,lift(Mod(k,n)^-1))))'%K)]
    halves=[int(v) for v in pari('my(H=[]); foreach(elldivpol(E,2)==0,z,0); H')] if False else []
    json.dump(dict(M=M,gx=c['gx'],mult=mult,div=div),open('res_%s.json'%nm,'w'))
    print('%-24s M=%3d  min x over kG: %3d bits (k=%d)   min x over G/k: %3d bits (k=%d)   %.0fs'%(nm,M,min(x.bit_length() for x in mult if x>0),min(range(K),key=lambda i:mult[i] if mult[i]>0 else 1<<999)+1,min(x.bit_length() for x in div if x>0),min(range(K),key=lambda i:div[i] if div[i]>0 else 1<<999)+1,time.time()-t0),flush=True)

