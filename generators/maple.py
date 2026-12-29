import sys; import lcgscan as L
P=10**12-11; A=427419669081
def chunks(s,W):
    for off in range(W):
        d=[int(s[i:i+W]) for i in range(off,len(s)-W+1,W)]
        if len(d)>=3: yield off,d; yield off,d[::-1]
hits=0;n=0
for nm,h in L.SEEDS.items():
    v=int(h,16)
    for rep in (str(v), h, str(v)[::-1]):
        if not rep.isdigit(): continue
        for W in (6,8,9,10,12):
            for off,d in chunks(rep,W):
                n+=1
                for M in (P,10**12,10**9,(1<<31)-1,2**31):
                    if all(x<M for x in d):
                        if all(A*d[i]%P==d[i+1] for i in range(len(d)-1)) and M==P: print('MAPLE',nm,W,off); hits+=1
                        try: a=d[1]*pow(d[0],-1,M)%M
                        except ValueError: continue
                        if all(a*d[i]%M==d[i+1] for i in range(len(d)-1)): print('mul',nm,M,W,off,a); hits+=1
                        if len(d)>=4:
                            d0=(d[1]-d[0])%M; d1=(d[2]-d[1])%M
                            try: a=d1*pow(d0,-1,M)%M
                            except ValueError: continue
                            c=(d[1]-a*d[0])%M
                            if all((a*d[i]+c)%M==d[i+1] for i in range(len(d)-1)): print('aff',nm,M,W,off,a,c); hits+=1
print('decimal-chunk tests',n,'hits',hits)
