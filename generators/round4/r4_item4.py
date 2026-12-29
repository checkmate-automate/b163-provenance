# Item 4: base points of the five B-curves (G, half-points, quarter-points) in both bases, against
#  (a) SHA-1 expansions of seed+c and seed||c, c<2^16 (verifiably-random-base-point style), prefix-18 match on the x-coordinate;
#  (b) the FreeLIP zrandom direct-x model (both versions, 26/62-bit digits, all layouts) via lip.scan.
import sys,os,csv,json,hashlib; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','common')); sys.path.insert(0,os.path.join(HERE,'..')); sys.path.insert(0,HERE)
import audit; from lib import grab
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import lip
seeds={'sect163r2':'85E25BFE5C86226CDB12016F7553F9D0E693A268','sect233r1':'74D59FF07F6B413D0EA14B344B20A2DB049B50C3','sect283r1':'77E2B07370EB0F832A6DD5B62DFC88CD06BB84BE','sect409r1':'4099B5A457F9D69F79213D094C4BCD4D4262210B','sect571r1':'2AA058F73A0E33AB486B0F610410C53A7F132310'}
hp=json.load(open(os.path.join(HERE,'..','..','basepoints','halfpoints.json')))
fields={r['curve']:(int(r['m']),int(r['polynomial'],16)) for r in csv.DictReader(open(os.path.join(HERE,'..','..','common','inputs.csv')))}
def xs_for(c,m,f):
    cv=grab(c); R=audit.matrix(m,f); inv=audit.inverse(R); out=[('Gx',cv['gx'])]
    for i,h in enumerate(hp.get(c,{}).get('half',[])): out.append(('half%d'%i,int(h[0],16) if isinstance(h,list) else int(h,16)))
    for i,h in enumerate(hp.get(c,{}).get('quarter',[])): out.append(('quarter%d'%i,int(h[0],16) if isinstance(h,list) else int(h,16)))
    return [(n+'/poly',v) for n,v in out]+[(n+'/normal',inv(v)) for n,v in out]
print('(a) x-coordinates vs SHA-1 expansions of seed+c and seed||c, c<65536')
for c,(m,f) in fields.items():
    s=int(seeds[c],16); targets={}
    for name,v in xs_for(c,m,f):
        L=(m+7)//8; b=v.to_bytes(L,'big'); targets[b[:18]]=name; targets[b[-18:]]=name+'(tail)'
    hits=[]
    for cc in range(65536):
        for inp in (((s+cc)%(1<<160)).to_bytes(20,'big'), s.to_bytes(20,'big')+cc.to_bytes(2,'big'), s.to_bytes(20,'big')+cc.to_bytes(4,'big'), s.to_bytes(20,'big')+str(cc).encode()):
            e=audit.expand(inp.hex(),m).to_bytes((m+7)//8,'big'); h=hashlib.sha1(inp).digest()
            for cand in (e[:18],e[-18:],h[:18],h[-18:]):
                if cand in targets: hits.append((c,cc,targets[cand]))
    print('  %-10s hits %s'%(c,hits))
print('(b) FreeLIP direct-x model on the same coordinates')
tot=0
for c,(m,f) in fields.items():
    for name,v in xs_for(c,m,f):
        L=(m+7)//8; n,h=lip.scan(c+':'+name,v.to_bytes(L,'big')); tot+=n
        if h: print('  HIT',h)
print('  FreeLIP tests run:',tot,'(no hit lines above means none)')
