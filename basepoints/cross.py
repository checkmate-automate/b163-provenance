import os
import json,glob,itertools,collections
vals=[]  # (curve,label,int)
for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'results','res_*.json')):
    nm=os.path.basename(f)[4:-5]; d=json.load(open(f))
    vals.append((nm,'G',d['gx']))
    for i,x in enumerate(d['mult']):
        if i>0 and x>0: vals.append((nm,'%d*G'%(i+1),x))
    for i,x in enumerate(d['div']):
        if i>0 and x>0: vals.append((nm,'G/%d'%(i+1),x))
hp=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'halfpoints.json')))
for nm,d in hp.items():
    for i,x in enumerate(d['half']): vals.append((nm,'half%d'%i,int(x,16)))
    for i,x in enumerate(d['quarter']): vals.append((nm,'quarter%d'%i,int(x,16)))
print('coordinates:',len(vals),'curves:',len(set(v[0] for v in vals)))
hx=[(n,l,v,'%x'%v) for n,l,v in vals]
# 1. shared prefixes / suffixes of >=14 hex (56 bits), different curves
def groups(keyf,tag):
    d=collections.defaultdict(list)
    for n,l,v,s in hx:
        if len(s)>=14: d[keyf(s)].append((n,l,s))
    for k,g in d.items():
        cs=set(n for n,_,_ in g)
        if len(cs)>1: print(tag,k,[(n,l) for n,l,_ in g][:6])
groups(lambda s:s[:14],'PREFIX14')
groups(lambda s:s[-14:],'SUFFIX14')
# 2. shared interior substrings >=31 hex via anchored 24-windows
W=24; idx=collections.defaultdict(list)
for i,(n,l,v,s) in enumerate(hx):
    for p in range(0,len(s)-W+1,8): idx[s[p:p+W]].append(i)
seen=set()
for j,(n,l,v,s) in enumerate(hx):
    for p in range(len(s)-W+1):
        for i in idx.get(s[p:p+W],()):
            if hx[i][0]==n: continue
            key=tuple(sorted((i,j)))
            if key in seen: continue
            seen.add(key)
            # extend match
            a,b=hx[i][3],s
            # longest common substring around this window
            best=0
            for q in range(len(a)-W+1):
                if a[q:q+W]==s[p:p+W]:
                    L=W
                    while q+L<len(a) and p+L<len(b) and a[q+L]==b[p+L]: L+=1
                    st=0
                    while q-st-1>=0 and p-st-1>=0 and a[q-st-1]==b[p-st-1]: st+=1
                    best=max(best,L+st)
            print('SUBSTR',best,'hex:',hx[i][0],hx[i][1],'~',n,l)
# 3. near-equal integers across curves
sv=sorted(hx,key=lambda t:t[2])
for (n1,l1,v1,_),(n2,l2,v2,_) in zip(sv,sv[1:]):
    if n1!=n2 and v2-v1<2**24 and v1>2**40: print('NEAR',n1,l1,n2,l2,'diff',v2-v1)
# 4. shortest x per curve relative to field size
print('\nshortest x per curve (bits below field size), all multiples/divisions/halves:')
best={}
for n,l,v,s in hx:
    if n not in best or v<best[n][1]: best[n]=(l,v)
for n,(l,v) in sorted(best.items()):
    M=int(hp[n]['M'],16) if n in hp else 0
    print('  %-24s %-10s %4d bits (field %d, deficit %d)'%(n,l,v.bit_length(),M,M-v.bit_length()))
