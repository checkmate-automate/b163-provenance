#include <stdio.h>
#include <stdint.h>
#include <string.h>
static const unsigned char S[20]={0x85,0xe2,0x5b,0xfe,0x5c,0x86,0x22,0x6c,0xdb,0x12,0x01,0x6f,0x75,0x53,0xf9,0xd0,0xe6,0x93,0xa2,0x68};
int main(){ long N=1L<<28; 
 /* track first occurrence of each 16-bit half (hi and lo) and each byte (hi) for rand() unseeded and lrand48 unseeded */
 static long fb[2][256], fh[3][65536]; memset(fb,0,sizeof fb); memset(fh,0,sizeof fh);
 uint32_t r=1; uint64_t x=0x1234ABCD330EULL;
 for(long i=1;i<=N;i++){ r=(r*1103515245u+12345u)&0x7fffffffu; x=(x*0x5DEECE66DULL+0xB)&0xFFFFFFFFFFFFULL; uint32_t l=(uint32_t)(x>>17);
  if(!fb[0][r>>23])fb[0][r>>23]=i; if(!fb[1][l>>23])fb[1][l>>23]=i; if(!fh[0][r>>15])fh[0][r>>15]=i; if(!fh[1][r&0xffff])fh[1][r&0xffff]=i; if(!fh[2][l>>15])fh[2][l>>15]=i; }
 const char*nb[2]={"rand byte_hi","lrand48 byte_hi"}; const char*nh[3]={"rand half_hi","rand half_lo","lrand48 half_hi"};
 for(int g=0;g<2;g++){ printf("%-16s first positions of the 20 bytes: ",nb[g]); for(int i=0;i<20;i++)printf("%ld ",fb[g][S[i]]); printf("\n"); }
 for(int g=0;g<3;g++){ printf("%-16s first positions of the 10 halves: ",nh[g]); for(int i=0;i<10;i++)printf("%ld ",fh[g][(S[2*i]<<8)|S[2*i+1]]); printf("\n"); }
 printf("(a shared unseeded program would show small, increasing positions; bytes are expected within ~256 and halves within ~65536 by chance)\n"); return 0; }
