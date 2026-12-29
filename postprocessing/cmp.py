import json,glob,hashlib,itertools
B='85e25bfe5c86226cdb12016f7553f9d0e693a268'; Bv=int(B,16)
res={}
for f in glob.glob('wb_4464126*.json')+glob.glob('wb_4464135*.json'):
    res.update(json.load(open(f)))
rows=[(int(t),r[0][0],r[0][1],r[0][2]) for t,r in res.items() if r]
print('clock values simulated:',len(res),' with a would-be seed:',len(rows))
import statistics
print('candidate index to first cofactor-2 prime: median %d, mean %.0f, max %d'%(statistics.median(k for _,k,_,_ in rows),statistics.mean(k for _,k,_,_ in rows),max(k for _,k,_,_ in rows)))
def lcs(a,b):
    best=0
    for i in range(len(a)):
        for j in range(len(b)):
            k=0
            while i+k<len(a) and j+k<len(b) and a[i+k]==b[j+k]: k+=1
            best=max(best,k)
    return best
def common_pos(a,b): return sum(1 for x,y in zip(a,b) if x==y)
best=[]
for t,k,s,bn in rows:
    v=int(s,16)
    x=v^Bv; d=abs(v-Bv)
    m=dict(t=t,k=k,seed=s,xor_wt=bin(x).count('1'),pos=common_pos(s,B),run=lcs(s,B),diff_bits=d.bit_length(),
           sha1=hashlib.sha1(bytes.fromhex(s)).hexdigest()==B, bn_eq=(bn==B[:len(bn)]) )
    best.append(m)
print('\nclosest by positional hex matches (random expectation 2.5 of 40):')
for m in sorted(best,key=lambda m:-m['pos'])[:5]: print(' ',m)
print('closest by longest common hex run (random expectation ~3):')
for m in sorted(best,key=lambda m:-m['run'])[:5]: print(' ',m)
print('closest by XOR weight (random expectation 80):')
for m in sorted(best,key=lambda m:m['xor_wt'])[:5]: print(' ',m)
print('smallest |difference| in bits (random ~159):')
for m in sorted(best,key=lambda m:m['diff_bits'])[:3]: print(' ',m)
print('any SHA-1 relation:',any(m['sha1'] for m in best))
# does published B-163 appear as ANY candidate (not just first valid) in these streams? -- covered by nistgen scan already
# the four real launches, for reference
for t in (446413329,446413432,446413509,446413564):
    r=res.get(str(t)); print('launch',t,'would-be 163-bit seed:',r[0][1] if r else None,'at candidate',r[0][0] if r else None)
