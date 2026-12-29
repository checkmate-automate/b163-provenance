// Item 10: SHA-1 / SHA-0 / RIPEMD-160 (and MD5 prefix) of the first N candidates of each known session stream, both packings,
// against the five orientations with the 18-byte window.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <openssl/sha.h>
#include <openssl/md5.h>
#include <openssl/ripemd.h>
#include "../sha0.h"
static const unsigned char T0d[20]={0x85,0xe2,0x5b,0xfe,0x5c,0x86,0x22,0x6c,0xdb,0x12,0x01,0x6f,0x75,0x53,0xf9,0xd0,0xe6,0x93,0xa2,0x68};
static unsigned char TG[5][20]; static int SKIP[5]={18,0,0,18,18};
static int eq18(const unsigned char*h,int t){for(int i=0;i<20;i++){if(i>=SKIP[t]&&i<SKIP[t]+2)continue;if(h[i]!=TG[t][i])return 0;}return 1;}
static void hall(const unsigned char*m,int n,const char*what,const char*sess,int k){unsigned char h[20];
 SHA1(m,n,h);for(int t=0;t<5;t++)if(eq18(h,t))printf("HIT sha1 %s %s k=%d t=%d\n",what,sess,k,t);
 sha0(m,n,h);for(int t=0;t<5;t++)if(eq18(h,t))printf("HIT sha0 %s %s k=%d t=%d\n",what,sess,k,t);
 RIPEMD160(m,n,h);for(int t=0;t<5;t++)if(eq18(h,t))printf("HIT ripemd %s %s k=%d t=%d\n",what,sess,k,t);
 MD5(m,n,h);for(int t=0;t<5;t++)if(!memcmp(h,TG[t],16))printf("HIT16 md5 %s %s k=%d t=%d\n",what,sess,k,t);}
static inline uint64_t step(uint64_t x){return (x*0x5DEECE66DULL+0xB)&0xFFFFFFFFFFFFULL;}
int main(int argc,char**argv){ int N=atoi(argv[1]);
 unsigned char T[20]; memcpy(T,T0d,20);
 if(argc>2 && !strcmp(argv[2],"--control")){ /* control: target := SHA-1 of the k=3 binBE candidate of the B-233 session; expect "HIT sha1 binBE B-233 k=3 t=0" */
  uint64_t x=((uint64_t)(uint32_t)446413329<<16)|0x330E; unsigned char b[20]; for(int k=0;k<=3;k++) for(int w=0;w<5;w++){x=step(x);uint32_t v=(uint32_t)(x>>17);b[4*w]=v>>24;b[4*w+1]=v>>16;b[4*w+2]=v>>8;b[4*w+3]=v;}
  SHA1(b,20,T); }
 memcpy(TG[0],T,20); for(int i=0;i<20;i++)TG[1][i]=T[19-i]; for(int i=0;i<20;i++){unsigned char b=T[19-i],r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);TG[2][i]=r;}
 for(int i=0;i<20;i++){unsigned char b=T[i],r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);TG[3][i]=r;} for(int i=0;i<20;i++){unsigned char b=T[i];TG[4][i]=(b<<4)|(b>>4);}
 struct{const char*n;long clk;} S[]={{"P-192",863215046},{"P-224",891705280},{"P-256",891705341},{"P-384",891705368},{"P-521",891705471},{"B-233",446413329},{"B-283",446413432},{"B-409",446413509},{"B-571",446413564},{"P-192-x962-1",863215046}};
 for(int s=0;s<9;s++){ uint64_t x=((uint64_t)(uint32_t)S[s].clk<<16)|0x330E; unsigned char p[20],b[20],le[20];
  for(int k=0;k<N;k++){ for(int i=0;i<20;i++){x=step(x);p[i]=(unsigned char)((x>>17)>>23);} hall(p,20,"prime",S[s].n,k); char hx[41]; for(int i=0;i<20;i++)sprintf(hx+2*i,"%02x",p[i]); hall((unsigned char*)hx,40,"prime-hex",S[s].n,k); }
  x=((uint64_t)(uint32_t)S[s].clk<<16)|0x330E;
  for(int k=0;k<N;k++){ for(int w=0;w<5;w++){x=step(x);uint32_t v=(uint32_t)(x>>17);b[4*w]=v>>24;b[4*w+1]=v>>16;b[4*w+2]=v>>8;b[4*w+3]=v;le[4*w]=v;le[4*w+1]=v>>8;le[4*w+2]=v>>16;le[4*w+3]=v>>24;} hall(b,20,"binBE",S[s].n,k); hall(le,20,"binLE",S[s].n,k); }
 }
 printf("done N=%d\n",N); return 0; }
