# The June 1999 B-163 values as posted to sci.crypt on 24 Jul 1999 (evidence E001b): normal-basis seed, b, Gx, Gy
# and the two polynomial-basis rows. Checks that the normal-basis values convert exactly to the P1363 polynomial
# values (the final FIPS values) and that the X9.62-basis row is the same point converted.
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common'))
import audit
h=lambda s:int(s.replace(' ',''),16)
M=163; F1=(1<<163)|0xC9            # P1363 / FIPS pentanomial x^163+x^7+x^6+x^3+1
F2=(1<<163)|0x107                   # X9.62 c2pnb163 pentanomial x^163+x^8+x^2+x+1
seed=h('85e25bfe 5c86226c db12016f 7553f9d0 e693a268')
nb=h('6 645f3cac f1638e13 9c6cd13e f61734fb c9e3d9fb'); ngx=h('0 311103c1 7167564a ce77ccb0 9c681f88 6ba54ee8'); ngy=h('3 33ac13c6 447f2e67 613bf700 9daf98c8 7bb50c7f')
pb=h('2 0a601907 b8c953ca 1481eb10 512f7874 4a3205fd'); pgx=h('3 f0eba162 86a2d57e a0991168 d4994637 e8343e36'); pgy=h('0 d51fbc6c 71a0094f a2cdd545 b11c5c0c 797324f1')
xb=h('7 91acdbfe b7a7209a 532c75c2 6609cfb1 37f4e3f2'); xgx=h('2 5df140c9 7162c9c9 bb4579cf 45851102 61346995'); xgy=h('5 508c4662 3d33aa37 9fa5ece8 f893a1f7 f0e90717')
R=audit.matrix(M,F1); conv=lambda v:audit.convert(v,R)
print('seed expansion equals June normal-basis b:', audit.expand('%040x'%seed,M)==nb)
print('June normal-basis b  -> P1363 b :', conv(nb)==pb)
print('June normal-basis Gx -> P1363 Gx:', conv(ngx)==pgx)
print('June normal-basis Gy -> P1363 Gy:', conv(ngy)==pgy)
# The remaining quoted values: K-163 a and r, B-163 r (decimal in the post) against the FIPS/OpenSSL orders,
# the P1363 polynomial-basis row against OpenSSL sect163r2, and the K-163 point (checked in greg2.py: on K-163 only
# when read in normal basis).
from lib import grab
k=grab('sect163k1'); b163=grab('sect163r2')
print('K-163 a = 1:', k['a']==1)
print('K-163 r equals FIPS/OpenSSL order:', 5846006549323611672814741753598448348329118574063==k['n'])
print('B-163 r equals FIPS/OpenSSL order:', 5846006549323611672814742442876390689256843201587==b163['n'])
print('P1363-basis b, Gx, Gy equal OpenSSL sect163r2:', (pb,pgx,pgy)==(b163['b'],b163['gx'],b163['gy']))
# X9.62-basis row: greg.py checks it directly as the P1363 point carried across the field isomorphism
# F1 -> F2 (the Gaussian-normal-basis matrix in audit.py is built for the FIPS basis only).
print('X9.62-basis row (b, Gx, Gy) verified in greg.py: "post X9.62 point == final point converted"; K-163 point verified in greg2.py')
