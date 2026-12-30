import hashlib,itertools,sys,os
_lcs=os.path.join(os.path.dirname(os.path.abspath(__file__)),'lcs.py')
exec(open(_lcs).read().split('# ---- B-163 probes')[0])  # rebuild corpus dict
B=0x85e25bfe5c86226cdb12016f7553f9d0e693a268; M=1<<160
vals={k:v for k,v in corpus.items()}
targets={B,int(bin(B)[2:].zfill(160)[::-1],2),(~B)&(M-1),int.from_bytes(B.to_bytes(20,'big')[::-1],'big')}
hits=[]
keys=list(vals)
# singles: hashes and simple transforms
for k in keys:
    v=vals[k]; bb=v.to_bytes((v.bit_length()+7)//8 or 1,'big')
    for hn,hf in (('sha1',hashlib.sha1),('md5',hashlib.md5),('sha1sha1',lambda x:hashlib.sha1(hashlib.sha1(x).digest()))):
        d=int.from_bytes(hf(bb).digest()[:20],'big')
        if d in targets: hits.append(('hash',hn,k))
    for t in (v&(M-1),(v>>1)&(M-1),(v<<1)&(M-1),(v>>(max(v.bit_length()-160,0)))&(M-1)):
        if t in targets: hits.append(('shift',k))
# pairs
for a,b in itertools.combinations_with_replacement(keys,2):
    x,y=vals[a]&(M-1),vals[b]&(M-1)
    for name,t in (('xor',x^y),('add',(x+y)%M),('sub',(x-y)%M),('sub2',(y-x)%M)):
        if t in targets: hits.append((name,a,b))
    ba=vals[a].to_bytes((vals[a].bit_length()+7)//8,'big'); bbb=vals[b].to_bytes((vals[b].bit_length()+7)//8,'big')
    for d in (hashlib.sha1(ba+bbb).digest(),hashlib.sha1(bbb+ba).digest()):
        if int.from_bytes(d,'big') in targets: hits.append(('sha1cat',a,b))
print('pairs tested:',len(keys)*(len(keys)+1)//2,'hits:',hits or 'NONE')
