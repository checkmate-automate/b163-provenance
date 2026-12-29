import wide163 as W, lcgscan as L, random, time
NEW={ # name:(a,c,bits)  historically published power-of-two LCGs not yet tested
 'bcpl':(2147001325,715136305,32),'watcom':(1103515245,12345,32),'glibc_old_rand':(1103515245,12345,31),
 'delphi':(134775813,1,32),'vb6':(1140671485,12820163,24),'cc65':(16843009,826366247,32),'newlib':(6364136223846793005,1,64),
 'mt_init':(1812433253,0,32),'knuth_tex':(1,0,32),'cray_ranf':(44485709377909,0,48),'minstd_2p32':(16807,0,32),
 'java_c':(25214903917,11,48),'rtl_uniform':(1664525,1013904223,32),'ibm_randu32':(65539,0,32),'sunos_rand':(1103515245,12345,32),
 'ultrix_rand':(1103515245,12345,31),'apple_crt':(16807,0,31),'nr_ranqd1':(1664525,1013904223,32),'knuth_mmix2':(6364136223846793005,1442695040888963407,64),
 'pcg_mult':(6364136223846793005,0,64),'lehmer64':(0xda942042e4dd58b5,0,64),'musl':(6364136223846793005,1,64),
 'ms_rand16':(214013,2531011,32),'zx81':(75,74,16),'cdc_mlcg':(2**7-1,0,48),'honeywell':(5**15,0,35),'ibm360_mlcg':(16807,0,31),
 'rand48_alt':(0x5DEECE66D,0,48),'knuth59':(13**13,0,59),'lavaux_janssens':(31167285,1,64),'fishman_moore':(742938285,0,31),
 'lecuyer88_a':(40014,0,31),'lecuyer88_b':(40692,0,31),'marsaglia_32':(69069,1,32),'glibc_random_init':(16807,0,31)}
W.GENS=NEW; W.SLOTS=[4,5,8,10,16,20,32,40]
t0=time.time()
# planted control through the new table
a,c,B=NEW['cray_ranf']; A,C=L.stride_params(a,c,2,B); x=random.Random(3).getrandbits(B)|1; ys=[]
for _ in range(10): ys.append((x>>12)&0xffff); x=(A*x+C)%(1<<B)
bs=''.join(format(y,'016b') for y in ys); ctl=bytes(int(bs[i:i+8],2) for i in range(0,160,8))
t,h=W.scan('CONTROL',ctl,3); print('control tests',t,'hits',[x[:8] for x in h][:3],flush=True)
tot=0;hits=[]
for nm,s in L.SEEDS.items():
    t,h=W.scan(nm,bytes.fromhex(s),3); tot+=t; hits+=h
print('NIST seeds tests',tot,'hits',hits,'time %.0fs'%(time.time()-t0))
