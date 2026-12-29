# Hashes of date and time strings, 1997-01-01 .. 1999-12-31, many formats, against the B-163 seed (and reversals).
import hashlib,datetime
T=0x85e25bfe5c86226cdb12016f7553f9d0e693a268
TB=int.from_bytes(T.to_bytes(20,'big')[::-1],'big'); TR=int(bin(T)[2:].zfill(160)[::-1],2)
targets={T:'seed',TB:'byte-rev',TR:'bit-rev'}
fmts=['%Y-%m-%d','%Y%m%d','%m/%d/%Y','%m/%d/%y','%d/%m/%Y','%d/%m/%y','%B %d, %Y','%b %d, %Y','%B %d %Y','%d %B %Y','%d %b %Y','%A, %B %d, %Y','%a %b %d %Y','%a, %d %b %Y','%Y-%m-%dT00:00:00Z','%Y/%m/%d','%y%m%d','%m-%d-%Y','%d-%m-%Y','%b %d %Y','%B %Y','%m/%Y','%Y%m','%d.%m.%Y','%Y.%m.%d','%d %B, %Y','%B %-d, %Y','%b. %d, %Y']
hs=lambda s:[hashlib.sha1(s).digest(),hashlib.sha1(hashlib.sha1(s).digest()).digest(),hashlib.new('ripemd160',s).digest(),hashlib.sha1(s+b'\n').digest(),hashlib.sha1(s.upper()).digest(),hashlib.sha1(s.lower()).digest()] if 'ripemd160' in hashlib.algorithms_available else [hashlib.sha1(s).digest(),hashlib.sha1(hashlib.sha1(s).digest()).digest(),hashlib.sha1(s+b'\n').digest(),hashlib.sha1(s.upper()).digest(),hashlib.sha1(s.lower()).digest()]
d=datetime.date(1997,1,1); n=0; hits=[]
while d<=datetime.date(1999,12,31):
    for f in fmts:
        try: s=d.strftime(f)
        except ValueError: continue
        for pre in ('','B-163 ','B163 ','NIST ','seed ','SEED ','Curve B-163 '):
            for enc in ((pre+s).encode(),):
                for h in hs(enc):
                    n+=1; v=int.from_bytes(h,'big')
                    if v in targets: hits.append((pre+s,targets[v]))
    d+=datetime.timedelta(days=1)
print('strings hashed',n,'hits',hits)
