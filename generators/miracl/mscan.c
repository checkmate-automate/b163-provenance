/* MIRACL brand()/irand() scan (Marsaglia-Zaman subtract-with-borrow, lags NK/NJ, init stride NV).
   Modern constants 37/24/14; 1990s constants 21/6/8 (commented in miracl.h).  Streams: quick-start default state
   (no irand), and irand(seed) for seed ranges.  Test: B-163 as 5 consecutive 32-bit words (LS-first as bigrand builds
   them, and MS-first), any start within the first 256 outputs; also 20 consecutive low bytes and 40 consecutive low nibbles
   (brand()%256, %16 as a "printable base" bigrand would give).  Build: gcc -O3 -fopenmp mscan.c -o mscan */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
static const unsigned char S[20]={0x85,0xe2,0x5b,0xfe,0x5c,0x86,0x22,0x6c,0xdb,0x12,0x01,0x6f,0x75,0x53,0xf9,0xd0,0xe6,0x93,0xa2,0x68};
static uint32_t WMS[5],WLS[5]; static long hits=0;
typedef struct{ uint32_t ira[64]; int rndptr; uint32_t borrow; int NK,NJ,NV; } mir;
static uint32_t brand(mir*m){ m->rndptr++; if(m->rndptr<m->NK) return m->ira[m->rndptr]; m->rndptr=0;
  for(int i=0,k=m->NK-m->NJ;i<m->NK;i++,k++){ if(k==m->NK)k=0; uint32_t t=m->ira[k]; uint32_t pdiff=t-m->ira[i]-m->borrow; if(pdiff<t)m->borrow=0; if(pdiff>t)m->borrow=1; m->ira[i]=pdiff; }
  return m->ira[0]; }
static void irand(mir*m,uint32_t seed){ m->borrow=0; m->rndptr=0; m->ira[0]=seed; uint32_t t,mm=1; for(int i=1;i<m->NK;i++){ int in=(m->NV*i)%m->NK; m->ira[in]=mm; t=mm; mm=seed-mm; seed=t; } for(int i=0;i<1000;i++)brand(m); }
static void quick(mir*m){ m->ira[0]=0x55555555; m->ira[1]=0x12345678; for(int i=2;i<m->NK;i++) m->ira[i]=m->ira[i-1]+m->ira[i-2]+0x1379BDF1; m->rndptr=m->NK; m->borrow=0; }
static void test(mir*m,const char*what,long seed){ uint32_t o[256]; for(int i=0;i<256;i++)o[i]=brand(m);
  for(int s=0;s+5<=256;s++){ if(!memcmp(o+s,WMS,20)||!memcmp(o+s,WLS,20)){
    #pragma omp critical
    { printf("HIT words %s seed=%ld start=%d\n",what,seed,s); hits++; } } }
  for(int s=0;s+20<=256;s++){ int ok=1; for(int i=0;i<20&&ok;i++) ok=((o[s+i]&0xff)==S[i]); if(ok){
    #pragma omp critical
    { printf("HIT bytes %s seed=%ld start=%d\n",what,seed,s); hits++; } } }
  for(int s=0;s+40<=256;s++){ int ok=1; for(int i=0;i<40&&ok;i++){ unsigned nib=i&1?S[i/2]&15:S[i/2]>>4; ok=((o[s+i]&0xf)==nib);} if(ok){
    #pragma omp critical
    { printf("HIT nibbles %s seed=%ld start=%d\n",what,seed,s); hits++; } } } }
int main(int argc,char**argv){ for(int i=0;i<5;i++){ WMS[i]=(S[4*i]<<24)|(S[4*i+1]<<16)|(S[4*i+2]<<8)|S[4*i+3]; } for(int i=0;i<5;i++)WLS[i]=WMS[4-i];
  int sets[2][3]={{37,24,14},{21,6,8}};
  long T0=atol(argv[1]),T1=atol(argv[2]);
  for(int c=0;c<2;c++){ mir m; m.NK=sets[c][0];m.NJ=sets[c][1];m.NV=sets[c][2]; quick(&m); char w[32]; sprintf(w,"quickstart NK=%d",m.NK); test(&m,w,-1);
    #pragma omp parallel for schedule(dynamic,4096)
    for(long t=T0;t<T1;t++){ mir mm; mm.NK=sets[c][0];mm.NJ=sets[c][1];mm.NV=sets[c][2]; irand(&mm,(uint32_t)t); char ww[32]; sprintf(ww,"irand NK=%d",mm.NK); test(&mm,ww,t); }
    fprintf(stderr,"set %d done\n",c); }
  printf("done %ld..%ld hits=%ld\n",T0,T1,hits); return 0; }
