// MT19937 (2002 init_genrand and 1998 init 69069) and glibc random() TYPE_3, seeded with t in [1995-01-01, 2000-01-01) and 0..2^20:
// does any of B-163 / SEED / XKEY appear as 5 words with stride k<=8 (word order fwd/rev, byte order BE/LE) among the first 5k outputs?
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
static uint32_t mt[624]; static int mti;
static void init2002(uint32_t s){mt[0]=s;for(mti=1;mti<624;mti++)mt[mti]=1812433253u*(mt[mti-1]^(mt[mti-1]>>30))+mti;}
static void init1998(uint32_t s){for(int i=0;i<624;i++){mt[i]=s&0xffff0000;s=69069*s+1;mt[i]|=(s&0xffff0000)>>16;s=69069*s+1;}mti=624;}
static uint32_t gen(void){static const uint32_t mag[2]={0,0x9908b0df};uint32_t y;
 if(mti>=624){int kk;for(kk=0;kk<227;kk++){y=(mt[kk]&0x80000000)|(mt[kk+1]&0x7fffffff);mt[kk]=mt[kk+397]^(y>>1)^mag[y&1];}
  for(;kk<623;kk++){y=(mt[kk]&0x80000000)|(mt[kk+1]&0x7fffffff);mt[kk]=mt[kk-227]^(y>>1)^mag[y&1];}
  y=(mt[623]&0x80000000)|(mt[0]&0x7fffffff);mt[623]=mt[396]^(y>>1)^mag[y&1];mti=0;}
 y=mt[mti++];y^=y>>11;y^=(y<<7)&0x9d2c5680;y^=(y<<15)&0xefc60000;return y^(y>>18);}
// glibc random() TYPE_3
static int32_t r[34]; static int fi,ri; static int32_t rst[344];
static void ginit(uint32_t s){int i;r[0]=s?s:1;for(i=1;i<31;i++){int64_t hi=r[i-1]/127773,lo=r[i-1]%127773;int64_t w=16807*lo-2836*hi;if(w<0)w+=2147483647;r[i]=(int32_t)w;}
 for(i=31;i<34;i++)r[i]=r[i-31];fi=3;ri=0; // emulate with ring of 34 then standard: we use the classic formulation
 for(i=34;i<344;i++){rst[i]=0;} }
// simpler exact glibc emulation (the well-known o[i] recurrence)
static uint32_t o[1024+400]; static int on;
static void glibc_seed(uint32_t s){int i;int32_t rr[344+1024];rr[0]=s?s:1;for(i=1;i<31;i++){int64_t hi=rr[i-1]/127773,lo=rr[i-1]%127773;int64_t w=16807*lo-2836*hi;if(w<0)w+=2147483647;rr[i]=(int32_t)w;}
 for(i=31;i<34;i++)rr[i]=rr[i-31]; for(i=34;i<344+64;i++)rr[i]=(int32_t)((uint32_t)rr[i-31]+(uint32_t)rr[i-3]); on=0;
 for(i=344;i<344+64;i++)o[on++]=((uint32_t)rr[i])>>1;}
static uint32_t T[3][5]={{0x85e25bfe,0x5c86226c,0xdb12016f,0x7553f9d0,0xe693a268},{0xd5014e4b,0x60ef2ba8,0xb6211b40,0x62ba3224,0xe0427dd3},{0xbd029bbe,0x7f51960b,0xcf9edb2b,0x61f06f0f,0xeb5a38b6}};
static uint32_t bsw(uint32_t x){return (x>>24)|((x>>8)&0xff00)|((x<<8)&0xff0000)|(x<<24);}
static int check(uint32_t *out,int n,const char*gen,uint32_t seed){int hits=0;
 for(int t=0;t<3;t++)for(int rev=0;rev<2;rev++)for(int bs=0;bs<2;bs++)for(int k=1;k<=8;k++)for(int off=0;off<k&&off+4*k<n;off++){int ok=1;
  for(int i=0;i<5&&ok;i++){uint32_t v=T[t][rev?4-i:i];if(bs)v=bsw(v);if(out[off+i*k]!=v)ok=0;}
  if(ok){printf("HIT %s seed=%u target=%d rev=%d byteswap=%d stride=%d off=%d\n",gen,seed,t,rev,bs,k,off);hits++;}}
 return hits;}
int main(int argc,char**argv){uint32_t out[64];long hits=0;
 if(argc>1){ // control: plant target 0 as MT2002 seed 4242 stride 3 outputs
  init2002(4242);for(int i=0;i<64;i++)out[i]=gen();for(int i=0;i<5;i++)T[0][i]=out[2+3*i];
  hits=check(out,64,"ctl-mt2002",4242);printf("control hits=%ld\n",hits);return 0;}
 uint32_t ranges[2][2]={{394459200u,473342400u},{315532800u,394459200u}};
 for(int rg=0;rg<2;rg++)for(uint32_t s=ranges[rg][0];s<ranges[rg][1];s++){
  init2002(s);for(int i=0;i<40;i++)out[i]=gen();hits+=check(out,40,"mt2002",s);
  init1998(s);for(int i=0;i<40;i++)out[i]=gen();hits+=check(out,40,"mt1998",s);
  glibc_seed(s);hits+=check(o,40,"glibc-random",s);}
 printf("done, hits=%ld\n",hits);}
