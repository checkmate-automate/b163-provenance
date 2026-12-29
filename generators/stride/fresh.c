// "Fresh process" model: targets as outputs of DEFAULT-seeded libc generators (no srand/srandom/srand48 call),
// any position in the first 2^22 outputs, any stride 1..64, word packings (32-bit, 31-bit) and byte packings.
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#define N (1u<<22)
static uint32_t T[3][5]={{0x85e25bfe,0x5c86226c,0xdb12016f,0x7553f9d0,0xe693a268},{0xd5014e4b,0x60ef2ba8,0xb6211b40,0x62ba3224,0xe0427dd3},{0xbd029bbe,0x7f51960b,0xcf9edb2b,0x61f06f0f,0xeb5a38b6}};
static const char*TN[3]={"B163","SEED","XKEY"};
static uint64_t *st; // raw states: 48-bit for drand48 family, 31-bit for rand/random
static long hits=0;
static void check_words(const char*gen,int (*get)(uint64_t,int,uint32_t*),int nk){ // nk packings
 for(int t=0;t<3;t++)for(int rev=0;rev<2;rev++)for(int pk=0;pk<nk;pk++){
  for(uint32_t i=0;i<N;i++){uint32_t v;if(!get(st[i],pk,&v))continue;if(v!=T[t][rev?4:0])continue;
   for(int k=1;k<=64&&i+4*k<N;k++){int ok=1;for(int j=1;j<5&&ok;j++){uint32_t u;if(!get(st[i+j*k],pk,&u)||u!=T[t][rev?4-j:j])ok=0;}
    if(ok){printf("HIT %s target=%s rev=%d packing=%d pos=%u stride=%d\n",gen,TN[t],rev,pk,i,k);hits++;}}}}}
static void check_bytes(const char*gen,int (*getb)(uint64_t,int,uint8_t*),int nk){
 uint8_t tb[3][20];for(int t=0;t<3;t++)for(int i=0;i<5;i++){tb[t][4*i]=T[t][i]>>24;tb[t][4*i+1]=T[t][i]>>16;tb[t][4*i+2]=T[t][i]>>8;tb[t][4*i+3]=T[t][i];}
 for(int t=0;t<3;t++)for(int rev=0;rev<2;rev++)for(int pk=0;pk<nk;pk++){
  for(uint32_t i=0;i<N;i++){uint8_t b;if(!getb(st[i],pk,&b))continue;if(b!=tb[t][rev?19:0])continue;
   for(int k=1;k<=64&&i+19*k<N;k++){int ok=1;for(int j=1;j<20&&ok;j++){uint8_t u;if(!getb(st[i+j*k],pk,&u)||u!=tb[t][rev?19-j:j])ok=0;}
    if(ok){printf("HIT %s bytes target=%s rev=%d packing=%d pos=%u stride=%d\n",gen,TN[t],rev,pk,i,k);hits++;}}}}}
// drand48 family packings
static int g48w(uint64_t s,int pk,uint32_t*v){switch(pk){case 0:*v=s>>16;return 1; /* mrand48 */ case 1:*v=(s>>17);return 1; /* lrand48 */ case 2:*v=(uint32_t)s;return 1; /* low 32 */ default:return 0;}}
static int g48b(uint64_t s,int pk,uint8_t*b){switch(pk){case 0:*b=s>>40;return 1;case 1:*b=(s>>17)&255;return 1;case 2:*b=s&255;return 1;case 3:*b=(s>>16)&255;return 1;case 4:*b=(s>>32)&255;return 1;default:return 0;}}
static int g31w(uint64_t s,int pk,uint32_t*v){switch(pk){case 0:*v=(uint32_t)s;return 1;default:return 0;}}
static int g31b(uint64_t s,int pk,uint8_t*b){switch(pk){case 0:*b=s>>23;return 1;case 1:*b=s&255;return 1;case 2:*b=(s>>8)&255;return 1;case 3:*b=(s>>16)&255;return 1;case 4:*b=(s>>15)&255;return 1;default:return 0;}}
int main(int argc,char**argv){st=malloc(sizeof(uint64_t)*N);
 if(argc>1){ // control: plant B163 := mrand48 default stream pos 1000 stride 7 (words) and SEED := rand() top bytes pos 5 stride 2
  uint64_t x=0x1234ABCD330Eull;for(uint32_t i=0;i<N;i++){x=(0x5DEECE66Dull*x+0xB)&0xffffffffffffull;st[i]=x;}
  for(int j=0;j<5;j++)T[0][j]=st[1000+7*j]>>16;
  uint32_t r=1;uint8_t sb[20];uint32_t rr[200];for(int i=0;i<200;i++){r=(1103515245u*r+12345u)&0x7fffffff;rr[i]=r;}
  for(int j=0;j<20;j++)sb[j]=rr[5+2*j]>>23;for(int i=0;i<5;i++)T[1][i]=(sb[4*i]<<24)|(sb[4*i+1]<<16)|(sb[4*i+2]<<8)|sb[4*i+3];
  check_words("ctl-drand48",g48w,3);
  x=1;for(uint32_t i=0;i<N;i++){x=(1103515245u*x+12345u)&0x7fffffff;st[i]=x;}check_bytes("ctl-rand",g31b,5);
  printf("control hits=%ld\n",hits);return 0;}
 uint64_t x=0x1234ABCD330Eull;for(uint32_t i=0;i<N;i++){x=(0x5DEECE66Dull*x+0xB)&0xffffffffffffull;st[i]=x;}
 check_words("drand48-default",g48w,3);check_bytes("drand48-default",g48b,5);
 x=1;for(uint32_t i=0;i<N;i++){x=(1103515245u*x+12345u)&0x7fffffff;st[i]=x;}
 check_words("rand-default",g31w,1);check_bytes("rand-default",g31b,5);
 // BSD/glibc random() TYPE_3 with default srandom(1)
 {int32_t *r=malloc(sizeof(int32_t)*(N+400));r[0]=1;for(int i=1;i<31;i++){int64_t hi=r[i-1]/127773,lo=r[i-1]%127773;int64_t w=16807*lo-2836*hi;if(w<0)w+=2147483647;r[i]=(int32_t)w;}
  for(int i=31;i<34;i++)r[i]=r[i-31];for(uint32_t i=34;i<N+344;i++)r[i]=(int32_t)((uint32_t)r[i-31]+(uint32_t)r[i-3]);
  for(uint32_t i=0;i<N;i++)st[i]=((uint32_t)r[i+344])>>1;}
 check_words("random-default",g31w,1);check_bytes("random-default",g31b,5);
 printf("done hits=%ld\n",hits);}
