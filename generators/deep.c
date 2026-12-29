// Item 7: SHA-1 of binary-packing candidates (five lrand48 words, BE and LE) to depth K for every halved-clock value in [T0,T1).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <openssl/sha.h>
static const unsigned char T0d[20]={0x85,0xe2,0x5b,0xfe,0x5c,0x86,0x22,0x6c,0xdb,0x12,0x01,0x6f,0x75,0x53,0xf9,0xd0,0xe6,0x93,0xa2,0x68};
static unsigned char TG[3][20]; static uint64_t tg8[3];
static inline uint64_t step(uint64_t x){return (x*0x5DEECE66DULL+0xB)&0xFFFFFFFFFFFFULL;}
int main(int argc,char**argv){ long T0=atol(argv[1]),T1=atol(argv[2]); int K=atoi(argv[3]);
 memcpy(TG[0],T0d,20); for(int i=0;i<20;i++)TG[1][i]=T0d[19-i]; for(int i=0;i<20;i++){unsigned char b=T0d[19-i],r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);TG[2][i]=r;}
 if(argc>4){for(int i=0;i<20;i++){unsigned v;sscanf(argv[4]+2*i,"%2x",&v);TG[0][i]=v;}}
 for(int t=0;t<3;t++)memcpy(&tg8[t],TG[t],8);
 #pragma omp parallel for schedule(dynamic,2048)
 for(long t=T0;t<T1;t++){ uint64_t x=((uint64_t)(uint32_t)t<<16)|0x330E; unsigned char b[20],le[20],h[20];
  for(int k=0;k<K;k++){ for(int w=0;w<5;w++){x=step(x);uint32_t v=(uint32_t)(x>>17); b[4*w]=v>>24;b[4*w+1]=v>>16;b[4*w+2]=v>>8;b[4*w+3]=v; le[4*w]=v;le[4*w+1]=v>>8;le[4*w+2]=v>>16;le[4*w+3]=v>>24;}
   SHA1(b,20,h); uint64_t q;memcpy(&q,h,8); for(int i=0;i<3;i++)if(q==tg8[i]&&!memcmp(h,TG[i],20))printf("HIT target%d BE clock=%ld k=%d\n",i,t,k);
   SHA1(le,20,h); memcpy(&q,h,8); for(int i=0;i<3;i++)if(q==tg8[i]&&!memcmp(h,TG[i],20))printf("HIT target%d LE clock=%ld k=%d\n",i,t,k); } }
 printf("done %ld..%ld K=%d\n",T0,T1,K); return 0; }
