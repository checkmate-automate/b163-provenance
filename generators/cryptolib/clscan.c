/* CryptoLib 1.1 (AT&T, 1995) reallyRandomBytes model without TRUERAND:
   srand(time(0)); each output byte = low 8 bits of h[0] of SHA-1 over the 4 native-order bytes of
   word = (rand()<<16) | (rand()&0xffff).  bufToBig makes buf[0] the least-significant byte.
   Scan seeds t = 1 .. TMAX for BSD rand / SVR4 rand / glibc random, LE and BE word layout,
   against B-163 seed, FIPS 186 SEED, FIPS 186 XKEY in both byte orders. */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <openssl/sha.h>
static const char *names[3]={"B163","SEED","XKEY"};
static const char *hexs[3]={"85E25BFE5C86226CDB12016F7553F9D0E693A268","D5014E4B60EF2BA8B6211B4062BA3224E0427DD3","BD029BBE7F51960BCF9EDB2B61F06F0FEB5A38B6"};
static uint8_t tg[6][20];
/* generators: 0 BSD 4.3 rand, 1 SVR4 rand, 2 glibc random (TYPE_3) */
static uint32_t bsd_x; static uint32_t svr_x;
static int32_t gr[34]; static int gi, gj;
static void gseed(int g, uint32_t s){
  if(g==0) bsd_x=s; else if(g==1) svr_x=s; else {
    int i; if(s==0) s=1; gr[0]=s;
    for(i=1;i<31;i++){ int64_t hi=gr[i-1]/127773, lo=gr[i-1]%127773; int64_t w=16807*lo-2836*hi; if(w<0) w+=2147483647; gr[i]=(int32_t)w; }
    for(i=31;i<34;i++) gr[i]=gr[i-31];
    gi=0; /* now discard 310 */
    { static int32_t o[344]; (void)o; }
  }
}
/* glibc random via the r[i] = r[i-3] + r[i-31] recurrence */
static int32_t grs[400]; static int gk;
static void gseed3(uint32_t s){ int i; if(s==0)s=1; grs[0]=s;
  for(i=1;i<31;i++){ int64_t hi=grs[i-1]/127773, lo=grs[i-1]%127773; int64_t w=16807*lo-2836*hi; if(w<0) w+=2147483647; grs[i]=(int32_t)w; }
  for(i=31;i<34;i++) grs[i]=grs[i-31];
  for(i=34;i<344;i++) grs[i]=(int32_t)((uint32_t)grs[i-31]+(uint32_t)grs[i-3]);
  gk=344; }
static uint32_t grand3(void){ grs[gk]=(int32_t)((uint32_t)grs[gk-31]+(uint32_t)grs[gk-3]); uint32_t o=((uint32_t)grs[gk])>>1; gk++; return o; }
static uint32_t nxt(int g){
  if(g==0){ bsd_x=(bsd_x*1103515245u+12345u)&0x7fffffffu; return bsd_x; }
  if(g==1){ svr_x=svr_x*1103515245u+12345u; return (svr_x>>16)&0x7fff; }
  return grand3();
}
static inline uint8_t byte_of(uint32_t w, int be){
  uint8_t m[4], d[20];
  if(be){ m[0]=w>>24; m[1]=w>>16; m[2]=w>>8; m[3]=w; } else { m[0]=w; m[1]=w>>8; m[2]=w>>16; m[3]=w>>24; }
  SHA1(m,4,d); return d[3]; /* low byte of h[0] */
}
int main(int argc,char**argv){
  uint32_t t0=strtoul(argv[1],0,10), t1=strtoul(argv[2],0,10);
  for(int k=0;k<3;k++) for(int i=0;i<20;i++){ unsigned v; sscanf(hexs[k]+2*i,"%2x",&v); tg[k][i]=v; tg[k+3][19-i]=v; }
  if(argc>3){ /* control: plant */ }
  long hits=0;
  for(int g=0; g<3; g++) for(int be=0; be<2; be++){
    for(uint32_t t=t0; t<t1; t++){
      if(g==2) gseed3(t); else gseed(g,t);
      uint32_t r1=nxt(g), r2=nxt(g); uint32_t w=(r1<<16)|(r2&0xffff);
      uint8_t b=byte_of(w,be);
      for(int k=0;k<6;k++) if(b==tg[k][0]){
        /* extend */
        int n=1; uint32_t sb=bsd_x, ss=svr_x; int sk=gk; /* save state */
        for(n=1;n<20;n++){ uint32_t a=nxt(g), c=nxt(g); if(byte_of((a<<16)|(c&0xffff),be)!=tg[k][n]) break; }
        if(n>=5){ printf("gen=%d be=%d t=%u target=%s%s matched %d bytes\n",g,be,t,names[k%3],k>=3?"(rev)":"",n); fflush(stdout); if(n==20) hits++; }
        bsd_x=sb; svr_x=ss; gk=sk;
      }
    }
    fprintf(stderr,"done gen=%d be=%d\n",g,be);
  }
  printf("hits=%ld\n",hits); return 0;
}
