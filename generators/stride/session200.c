// Item 7/8: clock-seeded sessions with rejection draws. Seeds: raw and halved seconds 1997-01-01..2000-01-01.
// MT19937 (2002 and 1998 inits): B-163/SEED/XKEY as 5 consecutive 32-bit words anywhere in the first 200 outputs,
// both word orders, both byte orders. BSD/glibc random() TYPE_3: as 20 consecutive bytes (top byte >>23, low byte,
// bits 15..8) anywhere in the first 200 outputs, both byte orders.
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#define NO 200
static uint32_t mt[624]; static int mti;
static void init2002(uint32_t s){mt[0]=s;for(mti=1;mti<624;mti++)mt[mti]=1812433253u*(mt[mti-1]^(mt[mti-1]>>30))+mti;}
static void init1998(uint32_t s){for(int i=0;i<624;i++){mt[i]=s&0xffff0000;s=69069*s+1;mt[i]|=(s&0xffff0000)>>16;s=69069*s+1;}mti=624;}
static uint32_t gen(void){static const uint32_t mag[2]={0,0x9908b0df};uint32_t y;
 if(mti>=624){int kk;for(kk=0;kk<227;kk++){y=(mt[kk]&0x80000000)|(mt[kk+1]&0x7fffffff);mt[kk]=mt[kk+397]^(y>>1)^mag[y&1];}
  for(;kk<623;kk++){y=(mt[kk]&0x80000000)|(mt[kk+1]&0x7fffffff);mt[kk]=mt[kk-227]^(y>>1)^mag[y&1];}
  y=(mt[623]&0x80000000)|(mt[0]&0x7fffffff);mt[623]=mt[396]^(y>>1)^mag[y&1];mti=0;}
 y=mt[mti++];y^=y>>11;y^=(y<<7)&0x9d2c5680;y^=(y<<15)&0xefc60000;return y^(y>>18);}
static uint32_t T[3][5]={{0x85e25bfe,0x5c86226c,0xdb12016f,0x7553f9d0,0xe693a268},{0xd5014e4b,0x60ef2ba8,0xb6211b40,0x62ba3224,0xe0427dd3},{0xbd029bbe,0x7f51960b,0xcf9edb2b,0x61f06f0f,0xeb5a38b6}};
static uint32_t W[12][5]; static uint8_t TB[6][20]; // word targets x (rev,bswap), byte targets x rev
static uint32_t bsw(uint32_t x){return (x>>24)|((x>>8)&0xff00)|((x<<8)&0xff0000)|(x<<24);}
static void prep(void){for(int t=0;t<3;t++)for(int rev=0;rev<2;rev++)for(int bs=0;bs<2;bs++)for(int i=0;i<5;i++){uint32_t v=T[t][rev?4-i:i];W[t*4+rev*2+bs][i]=bs?bsw(v):v;}
 for(int t=0;t<3;t++){uint8_t b[20];for(int i=0;i<5;i++){b[4*i]=T[t][i]>>24;b[4*i+1]=T[t][i]>>16;b[4*i+2]=T[t][i]>>8;b[4*i+3]=T[t][i];}
  for(int i=0;i<20;i++){TB[2*t][i]=b[i];TB[2*t+1][i]=b[19-i];}}}
static long hits=0;
static void chkw(uint32_t*o,const char*g,uint32_t s){for(int i=0;i+5<=NO;i++)for(int k=0;k<12;k++)if(o[i]==W[k][0]&&!memcmp(o+i,W[k],20)){printf("HIT %s seed=%u pos=%d target=%d\n",g,s,i,k/4);hits++;}}
static void chkb(uint32_t*o,const char*g,uint32_t s){static uint8_t b[3][NO];for(int i=0;i<NO;i++){b[0][i]=o[i]>>23;b[1][i]=o[i];b[2][i]=o[i]>>8;}
 for(int p=0;p<3;p++)for(int i=0;i+20<=NO;i++)for(int k=0;k<6;k++)if(b[p][i]==TB[k][0]&&!memcmp(b[p]+i,TB[k],20)){printf("HIT %s pack=%d seed=%u pos=%d target=%d\n",g,p,s,i,k/2);hits++;}}
static void randomTYPE3(uint32_t s,uint32_t*o){int32_t r[344+NO];r[0]=s?s:1;for(int i=1;i<31;i++){int64_t hi=r[i-1]/127773,lo=r[i-1]%127773;int64_t w=16807*lo-2836*hi;if(w<0)w+=2147483647;r[i]=(int32_t)w;}
 for(int i=31;i<34;i++)r[i]=r[i-31];for(int i=34;i<344+NO;i++)r[i]=(int32_t)((uint32_t)r[i-31]+(uint32_t)r[i-3]);for(int i=0;i<NO;i++)o[i]=((uint32_t)r[i+344])>>1;}
int main(int argc,char**argv){prep();uint32_t o[NO];
 if(argc>1){init1998(777);for(int i=0;i<NO;i++)o[i]=gen();for(int i=0;i<5;i++)T[0][i]=o[150+i];randomTYPE3(888,o);for(int i=0;i<20;i++){uint8_t v=o[100+i]>>23;((uint8_t*)0,0);}
  // plant: T[1] from random() top bytes pos 100
  uint8_t b[20];for(int i=0;i<20;i++)b[i]=o[100+i]>>23;for(int i=0;i<5;i++)T[1][i]=(b[4*i]<<24)|(b[4*i+1]<<16)|(b[4*i+2]<<8)|b[4*i+3];
  prep();init1998(777);for(int i=0;i<NO;i++)o[i]=gen();chkw(o,"ctl-mt1998",777);randomTYPE3(888,o);chkb(o,"ctl-random",888);printf("control hits=%ld\n",hits);return 0;}
 uint32_t R[2][2]={{852076800u,946684800u},{426038400u,473342400u}};
 for(int rg=0;rg<2;rg++)for(uint32_t s=R[rg][0];s<R[rg][1];s++){
  init2002(s);for(int i=0;i<NO;i++)o[i]=gen();chkw(o,"mt2002",s);
  init1998(s);for(int i=0;i<NO;i++)o[i]=gen();chkw(o,"mt1998",s);
  randomTYPE3(s,o);chkb(o,"random",s);}
 printf("done hits=%ld\n",hits);}
