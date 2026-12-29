// Hashed-output sweep: for every clock second in [T0,T1) (full clock, and halved if HALF=1), seed drand48/random()
// from it and SHA-1 the first K candidates under several packings; also SHA-1 of the decimal clock and of ctime().
// Targets: B-163 seed, its byte reversal, its bit reversal.  Build: gcc -O3 -fopenmp hashsweep.c -lcrypto
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <openssl/sha.h>
#include <openssl/md5.h>
#include <openssl/ripemd.h>
#include "sha0.h"
#include <omp.h>
static const unsigned char T0d[20]={0x85,0xe2,0x5b,0xfe,0x5c,0x86,0x22,0x6c,0xdb,0x12,0x01,0x6f,0x75,0x53,0xf9,0xd0,0xe6,0x93,0xa2,0x68};
static unsigned char TG[5][20]; static int SKIP[5]; /* index of first of the 2 bytes free for +k */
static uint64_t tg8[5];
static unsigned char T0v[20];
static void mk_targets(const char*hex){ unsigned char*T0_=T0v; if(hex){for(int i=0;i<20;i++){unsigned v;sscanf(hex+2*i,"%2x",&v);T0v[i]=v;}} else memcpy(T0v,T0d,20);
 memcpy(TG[0],T0_,20); for(int i=0;i<20;i++)TG[1][i]=T0_[19-i];
 for(int i=0;i<20;i++){unsigned char b=T0_[19-i],r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);TG[2][i]=r;}
 for(int i=0;i<20;i++){unsigned char b=T0_[i],r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);TG[3][i]=r;}   /* bits reversed within each byte */
 for(int i=0;i<20;i++){unsigned char b=T0_[i];TG[4][i]=(b<<4)|(b>>4);}                                  /* nibbles swapped */
 SKIP[0]=18;SKIP[1]=0;SKIP[2]=0;SKIP[3]=18;SKIP[4]=18;
 for(int t=0;t<5;t++){ unsigned char k[8]; memcpy(k,TG[t],8); if(SKIP[t]==0){k[0]=0;k[1]=0;} memcpy(&tg8[t],k,8);} }
static inline int eq18(const unsigned char*h,int t){ for(int i=0;i<20;i++){ if(i>=SKIP[t]&&i<SKIP[t]+2)continue; if(h[i]!=TG[t][i])return 0;} return 1; }
static inline void chk(const unsigned char*h,const char*what,long t,int k){ unsigned char m[8]; memcpy(m,h,8); uint64_t x; memcpy(&x,m,8); m[0]=0;m[1]=0; uint64_t x0; memcpy(&x0,m,8);
 for(int i=0;i<5;i++){ uint64_t want=tg8[i]; uint64_t have=(SKIP[i]==0)?x0:x; if(have==want&&eq18(h,i)){ printf("HIT target%d %s clock=%ld k=%d (18-byte match, full=%d)\n",i,what,t,k,!memcmp(h,TG[i],20));fflush(stdout);} } }
static inline void chk16(const unsigned char*h,const char*what,long t,int k){ for(int i=0;i<5;i++) if(!memcmp(h,TG[i],16)){ printf("HIT16 target%d %s clock=%ld k=%d\n",i,what,t,k);fflush(stdout);} }
static inline void hall(const unsigned char*m,int n,const char*what,long t,int k){ unsigned char h[20];
 SHA1(m,n,h);chk(h,what,t,k); sha0(m,n,h);chk(h,what,t,k); RIPEMD160(m,n,h);chk(h,what,t,k); MD5(m,n,h);chk16(h,what,t,k); }
static inline uint64_t step(uint64_t x){return (x*0x5DEECE66DULL+0xB)&0xFFFFFFFFFFFFULL;}
// glibc random() TYPE_3 (r[i]=r[i-3]+r[i-31])
typedef struct{int32_t r[31];int i;} grand;
static void gseed(grand*g,uint32_t seed){ int32_t r[344]; r[0]=seed?seed:1; for(int i=1;i<31;i++){ int64_t hi=r[i-1]/127773,lo=r[i-1]%127773; int64_t w=16807*lo-2836*hi; if(w<0)w+=2147483647; r[i]=(int32_t)w;} for(int i=31;i<34;i++)r[i]=r[i-31]; for(int i=34;i<344;i++)r[i]=(int32_t)((uint32_t)r[i-31]+(uint32_t)r[i-3]); memcpy(g->r,r+313,31*4); g->i=0; }
static inline uint32_t gnext(grand*g){ int idx=g->i%31; g->r[idx]=(int32_t)((uint32_t)g->r[idx]+(uint32_t)g->r[(idx+28)%31]); g->i++; return ((uint32_t)g->r[idx])>>1; }
int main(int argc,char**argv){ long T0=atol(argv[1]),T1=atol(argv[2]); int K=atoi(argv[3]); int half=atoi(argv[4]); mk_targets(argc>5?argv[5]:NULL);
 #pragma omp parallel for schedule(dynamic,4096)
 for(long t=T0;t<T1;t++){ unsigned char h[20],buf[64]; long clk=half? t/2 : t;
  // decimal clock and ctime strings
  int n=sprintf((char*)buf,"%ld",clk); hall(buf,n,"sha1(decimal clock)",clk,0);
  time_t tt=clk; char cs[32]; ctime_r(&tt,cs); int L=strlen(cs); hall((unsigned char*)cs,L,"sha1(ctime)",clk,0); hall((unsigned char*)cs,L-1,"sha1(ctime no nl)",clk,0);
  { uint32_t t4=(uint32_t)clk; uint64_t t8=(uint64_t)clk; unsigned char be4[4]={t4>>24,t4>>16,t4>>8,t4},be8[8]; for(int i=0;i<8;i++)be8[i]=t8>>(56-8*i);
    hall((unsigned char*)&t4,4,"h(time_t LE4)",clk,0); hall(be4,4,"h(time_t BE4)",clk,0); hall((unsigned char*)&t8,8,"h(time_t LE8)",clk,0); hall(be8,8,"h(time_t BE8)",clk,0);
    uint64_t st=((uint64_t)t4<<16)|0x330E; unsigned char s6[6]; for(int i=0;i<6;i++)s6[i]=st>>(40-8*i); hall(s6,6,"h(srand48 state BE6)",clk,0); hall((unsigned char*)&st,6,"h(srand48 state LE6)",clk,0); }
  { uint32_t mac=(uint32_t)(clk+2082844800UL); uint64_t ft=((uint64_t)clk+11644473600ULL)*10000000ULL; uint64_t vms=((uint64_t)clk+11644473600ULL)*10000000ULL; /* VMS epoch 1858; same as FILETIME? no: */ vms=((uint64_t)clk+3506716800ULL)*10000000ULL;
    unsigned char macbe[4]={mac>>24,mac>>16,mac>>8,mac}; hall((unsigned char*)&mac,4,"h(mac1904 LE4)",clk,0); hall(macbe,4,"h(mac1904 BE4)",clk,0);
    hall((unsigned char*)&ft,8,"h(FILETIME LE8)",clk,0); hall((unsigned char*)&vms,8,"h(VMS LE8)",clk,0);
    struct tm tmv; time_t tt2=clk; gmtime_r(&tt2,&tmv); uint32_t dos=((uint32_t)((tmv.tm_year-80)<<9|(tmv.tm_mon+1)<<5|tmv.tm_mday)<<16)|(tmv.tm_hour<<11|tmv.tm_min<<5|tmv.tm_sec/2); hall((unsigned char*)&dos,4,"h(DOS packed)",clk,0);
    uint64_t ms=(uint64_t)clk*1000ULL; hall((unsigned char*)&ms,8,"h(unix ms LE8)",clk,0); int nn=sprintf((char*)buf,"%llu",(unsigned long long)ms); hall(buf,nn,"h(decimal ms)",clk,0);
    uint64_t xs=((uint64_t)(uint32_t)clk<<16)|0x330E; char dec[512]; int dl=0; for(int i=0;i<5;i++){ xs=step(xs); dl+=sprintf(dec+dl,"%u",(unsigned)(xs>>17)); hall((unsigned char*)dec,dl,"h(decimal lrand48 concat)",clk,i); } }
  // drand48 from srand48(clk): prime packing (byte=lrand48>>23), binary packing (5 BE 32-bit words), LE words
  uint64_t x=((uint64_t)(uint32_t)clk<<16)|0x330E; unsigned char p[20],b[20],le[20]; int pi=0,bi=0;
  for(int k=0;k<K;k++){
   for(int i=0;i<20;i++){x=step(x);p[i]=(unsigned char)((x>>17)>>23);} hall(p,20,"sha1(prime packing)",clk,k);
   char hx[41]; for(int i=0;i<20;i++)sprintf(hx+2*i,"%02x",p[i]); hall((unsigned char*)hx,40,"sha1(hex prime packing)",clk,k);
  }
  x=((uint64_t)(uint32_t)clk<<16)|0x330E;
  for(int k=0;k<K;k++){ for(int w=0;w<5;w++){x=step(x);uint32_t v=(uint32_t)(x>>17); b[4*w]=v>>24;b[4*w+1]=v>>16;b[4*w+2]=v>>8;b[4*w+3]=v; le[4*w]=v;le[4*w+1]=v>>8;le[4*w+2]=v>>16;le[4*w+3]=v>>24;}
   hall(b,20,"sha1(binary packing BE)",clk,k); hall(le,20,"sha1(binary packing LE)",clk,k); }
  // glibc random() seeded from clk: low-byte packing and 32-bit LE words
  grand g; gseed(&g,(uint32_t)clk);
  for(int k=0;k<K;k++){ for(int i=0;i<20;i++)p[i]=(unsigned char)gnext(&g); hall(p,20,"sha1(random() bytes)",clk,k); }
  gseed(&g,(uint32_t)clk);
  for(int k=0;k<K;k++){ for(int w=0;w<5;w++){uint32_t v=gnext(&g); le[4*w]=v;le[4*w+1]=v>>8;le[4*w+2]=v>>16;le[4*w+3]=v>>24;} hall(le,20,"sha1(random() words LE)",clk,k); }
 }
 printf("done %ld..%ld K=%d half=%d\n",T0,T1,K,half); return 0; }
