/* Crypto++ LC_RNG (Wei Dai, 1995-): Park-Miller seed = 16807*seed mod 2^31-1 (Schrage), byte = XOR of the four bytes of seed.
   Byte derivation is endian-free. Full 2^31 seed space, 20 bytes, vs B-163 seed / FIPS 186 SEED / XKEY in both byte orders. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
static const char *names[3]={"B163","SEED","XKEY"};
static const char *hexs[3]={"85E25BFE5C86226CDB12016F7553F9D0E693A268","D5014E4B60EF2BA8B6211B4062BA3224E0427DD3","BD029BBE7F51960BCF9EDB2B61F06F0FEB5A38B6"};
static uint8_t tg[6][20];
static uint32_t A=48271,Q=44488,R=3399;
static inline uint32_t step(uint32_t s){ uint32_t hi=s/Q, lo=s%Q; int32_t t=A*lo-R*hi; return t>0?(uint32_t)t:(uint32_t)(t+2147483647); }
static inline uint8_t b(uint32_t s){ return (uint8_t)(s^(s>>8)^(s>>16)^(s>>24)); }
int main(int argc,char**argv){
  for(int k=0;k<3;k++) for(int i=0;i<20;i++){ unsigned v; sscanf(hexs[k]+2*i,"%2x",&v); tg[k][i]=v; tg[k+3][19-i]=v; }
  if(argc>2){ A=16807;Q=127773;R=2836; }
  if(argc>1 && strtoul(argv[1],0,10)>0){ uint32_t s=strtoul(argv[1],0,10); for(int i=0;i<20;i++){ s=step(s); printf("%02X",b(s)); } printf("\n"); return 0; }
  long hits=0;
  for(uint32_t seed=1; seed<2147483647u; seed++){
    uint32_t s=step(seed); uint8_t x=b(s);
    for(int k=0;k<6;k++) if(x==tg[k][0]){
      uint32_t u=s; int n;
      for(n=1;n<20;n++){ u=step(u); if(b(u)!=tg[k][n]) break; }
      if(n>=5){ printf("seed=%u target=%s%s matched %d bytes\n",seed,names[k%3],k>=3?"(rev)":"",n); if(n==20)hits++; }
    }
  }
  printf("hits=%ld\n",hits); return 0; }
