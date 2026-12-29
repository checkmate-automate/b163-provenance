// Round 5 item 5: FIPS 186 Appendix 3.1 (G from SHA) and 3.2 (G from DES) with "test" XKEYs and XSEED = time.
// x = G(t, (XKEY + XSEED) mod 2^160). t = SHA-1 IV for 3.1; for 3.2 t is unused per the standard (G(t,c) takes t as the 160-bit
// value and c; FIPS 186 App 3.2 text transcribed below). Control for 3.1: FIPS 186 App 5 example, XKEY bd029bbe..., XSEED 0 -> x = 2070b322...
// No public test vector exists for the App 3.2 DES construction; its implementation follows the text and is flagged as uncontrolled.
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <openssl/des.h>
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
// App 3.2: x_i = t_i ^ c_i; for i=1..5: b1 = c_{((i+3) mod 5)+1}, b2 = c_{((i+2) mod 5)+1}, a1 = x_i, a2 = x_{(i mod 5)+1} ^ x_{((i+3) mod 5)+1};
// A = a1||a2; B = b1'||b2 with b1' = low 24 bits of b1 (56-bit K); y_i = DES_K(A) (y_i1||y_i2); z_i = y_i1 ^ x_{((i+1) mod 5)+1} ^ y_i2 ^ x_{((i+3) mod 5)+1}... 
// The standard: "z_i = y_i1 XOR x_{((i+1) mod 5)+1} XOR x_{((i+3) mod 5)+1}" with y_i treated as two 32-bit halves and y_i = y_i1 ^ y_i2 folded. Implemented as folded.
static void gdes(const uint32_t t[5], const uint32_t c[5], uint32_t z[5]){
  uint32_t x[5]; for(int i=0;i<5;i++)x[i]=t[i]^c[i];
  for(int i=0;i<5;i++){ // i is 0-based: standard's i+1
    uint32_t b1=c[(i+3)%5], b2=c[(i+2)%5], a1=x[i], a2=x[(i+1)%5]^x[(i+4)%5];
    uint64_t K56=((uint64_t)(b1&0xFFFFFF)<<32)|b2; // 56 bits
    // expand 56-bit K to 64-bit DES key (7 bits per byte, parity ignored by DES)
    DES_cblock key; for(int j=0;j<8;j++){ key[j]=(uint8_t)(((K56>>(56-7*(j+1)))&0x7F)<<1); }
    DES_key_schedule ks; DES_set_key_unchecked(&key,&ks);
    DES_cblock A,Y; A[0]=a1>>24;A[1]=a1>>16;A[2]=a1>>8;A[3]=a1;A[4]=a2>>24;A[5]=a2>>16;A[6]=a2>>8;A[7]=a2;
    DES_ecb_encrypt(&A,&Y,&ks,DES_ENCRYPT);
    uint32_t y1=((uint32_t)Y[0]<<24)|((uint32_t)Y[1]<<16)|((uint32_t)Y[2]<<8)|Y[3], y2=((uint32_t)Y[4]<<24)|((uint32_t)Y[5]<<16)|((uint32_t)Y[6]<<8)|Y[7];
    z[i]=y1^y2^x[(i+2)%5]^x[(i+4)%5];
  }
}
static const uint32_t TG0[5]={0x85E25BFE,0x5C86226C,0xDB12016F,0x7553F9D0,0xE693A268};
static uint32_t TG[5][5];
static void add160(uint32_t r[5],const uint32_t a[5],const uint32_t b[5]){uint64_t cy=0;for(int i=4;i>=0;i--){uint64_t s=(uint64_t)a[i]+b[i]+cy;r[i]=(uint32_t)s;cy=s>>32;}}
static int match(const uint32_t o[5]){for(int t=0;t<5;t++){if(o[0]==TG[t][0]&&o[1]==TG[t][1]&&o[2]==TG[t][2]&&o[3]==TG[t][3]&&(o[4]>>16)==(TG[t][4]>>16))return t+1;}return 0;}
int main(int argc,char**argv){
  // orientations
  for(int i=0;i<5;i++)TG[0][i]=TG0[i];
  uint8_t s[20];for(int i=0;i<5;i++){s[4*i]=TG0[i]>>24;s[4*i+1]=TG0[i]>>16;s[4*i+2]=TG0[i]>>8;s[4*i+3]=TG0[i];}
  uint8_t v[5][20]; for(int i=0;i<20;i++){v[1][i]=s[19-i]; uint8_t b=s[19-i],r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);v[2][i]=r; b=s[i];r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);v[3][i]=r; v[4][i]=(s[i]<<4)|(s[i]>>4);}
  for(int t=1;t<5;t++)for(int i=0;i<5;i++)TG[t][i]=((uint32_t)v[t][4*i]<<24)|((uint32_t)v[t][4*i+1]<<16)|((uint32_t)v[t][4*i+2]<<8)|v[t][4*i+3];
  // control 3.1
  {uint32_t xk[5]={0xbd029bbe,0x7f51960b,0xcf9edb2b,0x61f06f0f,0xeb5a38b6},m[16]={0},o[5];for(int i=0;i<5;i++)m[i]=xk[i];comp(IV,m,o);
   printf("control App.5 x=%08x%08x%08x%08x%08x expect 2070b3223dba372fde1c0ffc7b2e3b498b260614 -> %s\n",o[0],o[1],o[2],o[3],o[4],(o[0]==0x2070b322&&o[4]==0x8b260614)?"OK":"MISMATCH");}
  const uint32_t KEYS[][5]={{0,0,0,0,0},{0x01234567,0x89abcdef,0x01234567,0x89abcdef,0x01234567},{0xfedcba98,0x76543210,0xfedcba98,0x76543210,0xfedcba98},
    {0xbd029bbe,0x7f51960b,0xcf9edb2b,0x61f06f0f,0xeb5a38b6},{0xd5014e4b,0x60ef2ba8,0xb6211b40,0x62ba3224,0xe0427dd3}, // App.5 XKEY, App.5 SEED
    {0xffffffff,0xffffffff,0xffffffff,0xffffffff,0xffffffff},{0x0123456789>>8,0,0,0,0},{0x3b3898371520f75e&0xffffffff,0,0,0,0}};
  int NK=8; long t0=atol(argv[1]), t1=atol(argv[2]); long hits=0;
  for(long tt=t0;tt<t1;tt++){
    uint32_t xs[4][5]={{0}}; xs[0][4]=(uint32_t)tt; xs[1][0]=(uint32_t)tt; uint32_t le=((tt&0xff)<<24)|((tt&0xff00)<<8)|((tt>>8)&0xff00)|((tt>>24)&0xff); xs[2][4]=le; xs[3][0]=le;
    for(int k=0;k<NK;k++)for(int p=0;p<4;p++){
      uint32_t c[5],m[16]={0},o[5]; add160(c,KEYS[k],xs[p]); for(int i=0;i<5;i++)m[i]=c[i];
      comp(IV,m,o); int h=match(o); if(h){printf("HIT 3.1 key=%d place=%d t=%ld orient=%d\n",k,p,tt,h-1);hits++;}
      // also XKEY=time, XSEED=key (swap) is the same sum; and x = G(t, XKEY) with t = c? skip
      gdes(IV,c,o); h=match(o); if(h){printf("HIT 3.2 key=%d place=%d t=%ld orient=%d\n",k,p,tt,h-1);hits++;}
      // 3.2 with t = XKEY (the standard allows t as the 160-bit key), c = XSEED
      gdes(KEYS[k],xs[p],o); h=match(o); if(h){printf("HIT 3.2b key=%d place=%d t=%ld orient=%d\n",k,p,tt,h-1);hits++;}
    }
  }
  printf("done %ld..%ld hits=%ld\n",t0,t1,hits); return 0; }
