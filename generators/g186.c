// FIPS 186 Appendix 3.1 generator G(t,c): SHA-1 compression function with IV t on the 512-bit block = c (b bits) padded with zeros.
// Test x = G(t, XKEY) for XKEY = small integers / timestamps (placed as big-endian in low bits, or left-aligned) against NIST seeds.
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
static const uint32_t T[10][5]={
 {0x85E25BFE,0x5C86226C,0xDB12016F,0x7553F9D0,0xE693A268}, // B-163
 {0x74D59FF0,0x7F6B413D,0x0EA14B34,0x4B20A2DB,0x049B50C3}, // B-233
 {0x77E2B073,0x70EB0F83,0x2A6DD5B6,0x2DFC88CD,0x06BB84BE}, // B-283
 {0x4099B5A4,0x57F9D69F,0x79213D09,0x4C4BCD4D,0x4262210B}, // B-409
 {0x2AA058F7,0x3A0E33AB,0x486B0F61,0x0410C53A,0x7F132310}, // B-571
 {0x3045AE6F,0xC8422F64,0xED579528,0xD38120EA,0xE12196D5}, // P-192
 {0xBD713447,0x99D5C7FC,0xDC45B59F,0xA3B9AB8F,0x6A948BC5}, // P-224
 {0xC49D3608,0x86E70493,0x6A6678E1,0x139D26B7,0x819F7E90}, // P-256
 {0xA335926A,0xA319A27A,0x1D00896A,0x6773A482,0x7ACDAC73}, // P-384
 {0xD09E8800,0x291CB853,0x96CC6717,0x393284AA,0xA0DA64BA}};// P-521
#define ROL(x,n) (((x)<<(n))|((x)>>(32-(n))))
static void comp(const uint32_t iv[5], const uint32_t m[16], uint32_t out[5]){
  uint32_t w[80]; for(int i=0;i<16;i++)w[i]=m[i];
  for(int i=16;i<80;i++)w[i]=ROL(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);
  uint32_t a=iv[0],b=iv[1],c=iv[2],d=iv[3],e=iv[4],f,k,t;
  for(int i=0;i<80;i++){
    if(i<20){f=(b&c)|(~b&d);k=0x5A827999;}else if(i<40){f=b^c^d;k=0x6ED9EBA1;}
    else if(i<60){f=(b&c)|(b&d)|(c&d);k=0x8F1BBCDC;}else{f=b^c^d;k=0xCA62C1D6;}
    t=ROL(a,5)+f+e+k+w[i]; e=d;d=c;c=ROL(b,30);b=a;a=t;}
  out[0]=iv[0]+a;out[1]=iv[1]+b;out[2]=iv[2]+c;out[3]=iv[3]+d;out[4]=iv[4]+e;
}
static const uint32_t IV[5]={0x67452301,0xEFCDAB89,0x98BADCFE,0x10325476,0xC3D2E1F0};
static int check(const uint32_t o[5],const char*tag,uint64_t key){
  for(int i=0;i<10;i++) if(!memcmp(o,T[i],20)){printf("HIT target %d layout %s key %llu\n",i,tag,(unsigned long long)key);fflush(stdout);return 1;}
  return 0;
}
int main(int argc,char**argv){
  uint64_t lo=strtoull(argv[1],0,10),hi=strtoull(argv[2],0,10); uint32_t m[16],o[5]; long hits=0;
  // planted control: key 123456789, layout A -> replace T[9] with its output when argv[3]=="ctl"
  if(argc>3){memset(m,0,64);m[15]=123456789u;comp(IV,m,o);memcpy((void*)T[9],o,20);}
  for(uint64_t k=lo;k<hi;k++){
    // A: 32-bit key right-aligned in a 160-bit XKEY (b=160) occupying words 0..4 -> word 4
    memset(m,0,64); m[4]=(uint32_t)k; comp(IV,m,o); hits+=check(o,"xkey160-le",k);
    // B: key in word 0 (left-aligned / b=32)
    memset(m,0,64); m[0]=(uint32_t)k; comp(IV,m,o); hits+=check(o,"word0",k);
    // C: key right-aligned at end of the 512-bit block (word 15)
    memset(m,0,64); m[15]=(uint32_t)k; comp(IV,m,o); hits+=check(o,"word15",k);
    // D: 64-bit key words 3,4 (b=160, key >2^32 e.g. microsecond times) -- only lower 32 here
    // E: with SHA-1 style padding of a 32-bit message (i.e. plain SHA-1 of 4 bytes big-endian)
    memset(m,0,64); m[0]=(uint32_t)k; m[1]=0x80000000u; m[15]=32; comp(IV,m,o); hits+=check(o,"sha1_be32",k);
    // F: plain SHA-1 of 4 bytes little-endian
    memset(m,0,64); uint32_t kl=((k&0xff)<<24)|((k&0xff00)<<8)|((k>>8)&0xff00)|((k>>24)&0xff); m[0]=kl; m[1]=0x80000000u; m[15]=32; comp(IV,m,o); hits+=check(o,"sha1_le32",k);
  }
  printf("done %llu..%llu hits %ld\n",(unsigned long long)lo,(unsigned long long)hi,hits);
}
