# Round 5 item 7: neighbour sweep with relaxed acceptance (N = 2*prime or 4*prime, a=1), seed-400..seed+400, GNB-converted 163-bit curves.
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','common')); import audit,cypari2
pari=cypari2.Pari(); pari.allocatemem(2**30)
S0=int('85e25bfe5c86226cdb12016f7553f9d0e693a268',16); f163=(1<<163)|0xC9; R=audit.matrix(163,f163)
el=lambda v:(' + '.join('t^%d'%i for i in range(v.bit_length()) if v>>i&1)) or '0'
def N(b): return int(pari("my(g=ffgen(Mod(1,2)*(%s),'t)); ellcard(ellinit([1,1,0,0,subst(%s,'t,g)],g))"%(el(f163),el(b))))
acc2=[];acc4=[]
for k in range(-400,401):
    n=N(audit.convert(audit.expand('%040x'%((S0+k)%(1<<160)),163),R))
    if n%2==0 and pari.isprime(n//2): acc2.append(k)
    elif n%4==0 and pari.isprime(n//4): acc4.append(k)
print('h=2 acceptable:',acc2); print('h=4 only acceptable:',acc4)
below=[k for k in acc2+acc4 if k<0]; print('nearest acceptable below under h<=4: %d -> increment start window length %d (was 182 under h=2)'%(max(below),-max(below)))
