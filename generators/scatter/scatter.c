/* Scattered-draw scan: do the B-163 chunks occur IN ORDER (any gaps) within a window of W outputs of a clock-seeded
   generator?  Generators: lrand48 (srand48(t)), BSD rand (srand(t)).  Clocks t in [T0,T1), raw and halved (t/2).
   Chunkings: lrand48 bytes (out>>23), lrand48 half-words (out>>15), mrand48 32-bit words; BSD rand bytes (state>>23),
   low bytes (state&0xff), half-words (state>>15), low half (state&0xffff), v7 15-bit ((state>>16)&0x7fff).
   Targets: seed as printed (MS first) and reversed chunk order (LS first).  Greedy in-order matching is exact for
   subsequence existence.  Build: gcc -O3 -fopenmp scatter.c -o scatter */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
#define W 64
static const unsigned char S[20]={0x85,0xe2,0x5b,0xfe,0x5c,0x86,0x22,0x6c,0xdb,0x12,0x01,0x6f,0x75,0x53,0xf9,0xd0,0xe6,0x93,0xa2,0x68};
typedef struct{ const char*name; int n; uint32_t t[2][20]; } tgt;  /* [0]=MS order, [1]=LS order */
static tgt TB,TH,TV,TW; static long hits=0;
static void mk(void){
  TB.name="bytes";TB.n=20; for(int i=0;i<20;i++){TB.t[0][i]=S[i];TB.t[1][i]=S[19-i];}
  TH.name="half";TH.n=10; for(int i=0;i<10;i++){uint32_t v=(S[2*i]<<8)|S[2*i+1];TH.t[0][i]=v;TH.t[1][9-i]=v;}
  TV.name="v7_15bit";TV.n=11; /* 160 bits as 11 x 15-bit chunks (last padded) MS first; LS mirrored */
  { unsigned __int128 x=0; for(int i=0;i<20;i++)x=(x<<8)|S[i]; uint32_t c[11]; for(int i=10;i>=0;i--){c[i]=(uint32_t)(x&0x7fff);x>>=15;} /* c[0] holds top 10 bits */
    for(int i=0;i<11;i++){TV.t[0][i]=c[i];TV.t[1][10-i]=c[i];} }
  TW.name="word32";TW.n=5; for(int i=0;i<5;i++){uint32_t v=(S[4*i]<<24)|(S[4*i+1]<<16)|(S[4*i+2]<<8)|S[4*i+3];TW.t[0][i]=v;TW.t[1][4-i]=v;}
}
static inline int match(const uint32_t*out,int n_out,const tgt*T){ for(int o=0;o<2;o++){ int j=0; for(int i=0;i<n_out&&j<T->n;i++) if(out[i]==T->t[o][j]) j++; if(j==T->n) return o+1; } return 0; }
static void report(const char*gen,const char*chunk,long t,int half,int o){
  #pragma omp critical
  { printf("HIT gen=%s chunk=%s clock=%ld halved=%d order=%s\n",gen,chunk,t,half,o==1?"MS":"LS"); fflush(stdout); hits++; } }
int main(int argc,char**argv){ long T0=atol(argv[1]),T1=atol(argv[2]); int plant=argc>3; mk();
  if(plant){ /* control: overwrite byte target with lrand48 bytes from seed 123456789 at scattered positions */
    uint64_t x=((uint64_t)123456789u<<16)|0x330E; uint32_t b[W]; for(int i=0;i<W;i++){x=(x*0x5DEECE66DULL+0xB)&0xFFFFFFFFFFFFULL; b[i]=(uint32_t)((x>>17)>>23);} 
    int pos[20]={0,2,3,5,9,10,11,15,16,17,20,22,25,26,27,30,33,37,40,44}; for(int i=0;i<20;i++){TB.t[0][i]=b[pos[i]];TB.t[1][19-i]=b[pos[i]];} }
  #pragma omp parallel for schedule(dynamic,65536)
  for(long t=T0;t<T1;t++){
    for(int half=0;half<2;half++){ long clk=half?t/2:t; if(half&&(t&1)) continue;
      /* lrand48 */
      uint64_t x=((uint64_t)(uint32_t)clk<<16)|0x330E; uint32_t lb[W],lh[W],lw[W];
      for(int i=0;i<W;i++){ x=(x*0x5DEECE66DULL+0xB)&0xFFFFFFFFFFFFULL; uint32_t l=(uint32_t)(x>>17); lb[i]=l>>23; lh[i]=l>>15; lw[i]=(uint32_t)(x>>16); }
      int o; if((o=match(lb,W,&TB)))report("lrand48","bytes",clk,half,o); if((o=match(lh,W,&TH)))report("lrand48","half",clk,half,o); if((o=match(lw,W,&TW)))report("mrand48","word32",clk,half,o);
      /* BSD rand */
      uint32_t r=(uint32_t)clk; uint32_t rb[W],rlb[W],rh[W],rlh[W],rv[W];
      for(int i=0;i<W;i++){ r=(r*1103515245u+12345u)&0x7fffffffu; rb[i]=r>>23; rlb[i]=r&0xff; rh[i]=r>>15; rlh[i]=r&0xffff; rv[i]=(r>>16)&0x7fff; }
      if((o=match(rb,W,&TB)))report("rand","bytes_hi",clk,half,o); if((o=match(rlb,W,&TB)))report("rand","bytes_lo",clk,half,o);
      if((o=match(rh,W,&TH)))report("rand","half_hi",clk,half,o); if((o=match(rlh,W,&TH)))report("rand","half_lo",clk,half,o); if((o=match(rv,W,&TV)))report("rand","v7_15bit",clk,half,o);
    } }
  printf("done %ld..%ld hits=%ld\n",T0,T1,hits); return 0; }
