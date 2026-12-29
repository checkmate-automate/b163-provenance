// NTL (3.x-9.3 era) SetSeed/RandomBits generator, ported from ntl-5.1a ZZ.c: MD5-iterated key -> arc4 -> bytes (little-endian ZZ).
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
static const char *NAMES[10]={"B-163","B-233","B-283","B-409","B-571","P-192","P-224","P-256","P-384","P-521"};
static const char *SEEDS[10]={"85e25bfe5c86226cdb12016f7553f9d0e693a268","74d59ff07f6b413d0ea14b344b20a2db049b50c3","77e2b07370eb0f832a6dd5b62dfc88cd06bb84be","4099b5a457f9d69f79213d094c4bcd4d4262210b","2aa058f73a0e33ab486b0f610410c53a7f132310","3045ae6fc8422f64ed579528d38120eae12196d5","bd71344799d5c7fcdc45b59fa3b9ab8f6a948bc5","c49d360886e704936a6678e1139d26b7819f7e90","a335926aa319a27a1d00896a6773a4827acdac73","d09e8800291cb85396cc6717393284aaa0da64ba"};
static uint8_t T[64][20]; static uint32_t T4[64]; static int NT=0; static int8_t BK[256][8]; static int BN[256];
static void add1(const uint8_t*s){ memcpy(T[NT],s,20); memcpy(&T4[NT],s,4); BK[s[0]][BN[s[0]]++]=NT; NT++; }
static void addt(const uint8_t*s){ add1(s); uint8_t r[20]; for(int i=0;i<20;i++) r[i]=s[19-i]; add1(r); }
static long hits=0;
static void scanbuf(const uint8_t*buf,long len,const char*tag,uint64_t key){
  for(long o=0;o+20<=len;o++){ int b=buf[o]; if(!BN[b]) continue; uint32_t w; memcpy(&w,buf+o,4);
    for(int q=0;q<BN[b];q++){ int t=BK[b][q]; if(w==T4[t]&&!memcmp(buf+o,T[t],20)){ printf("HIT %s key=%llu byte_offset=%ld target=%s%s\n",tag,(unsigned long long)key,o,t<20?NAMES[t/2]:"CONTROL",(t&1)?" (byte-reversed = big-endian ZZ)":""); fflush(stdout); hits++; } } }
}
/* MD5 compress (RFC 1321) */
#define F(x,y,z) (((x)&(y))|((~x)&(z)))
#define G(x,y,z) (((x)&(z))|((y)&(~z)))
#define H(x,y,z) ((x)^(y)^(z))
#define I(x,y,z) ((y)^((x)|(~z)))
#define ROT(x,n) (((x)<<(n))|((x)>>(32-(n))))
#define STEP(f,a,b,c,d,x,s,ac) { a+=f(b,c,d)+x+(uint32_t)(ac); a=ROT(a,s); a+=b; }
static void md5c(uint32_t*buf,const uint32_t*in){
  uint32_t a=buf[0],b=buf[1],c=buf[2],d=buf[3];
  STEP(F,a,b,c,d,in[0],7,0xd76aa478);STEP(F,d,a,b,c,in[1],12,0xe8c7b756);STEP(F,c,d,a,b,in[2],17,0x242070db);STEP(F,b,c,d,a,in[3],22,0xc1bdceee);
  STEP(F,a,b,c,d,in[4],7,0xf57c0faf);STEP(F,d,a,b,c,in[5],12,0x4787c62a);STEP(F,c,d,a,b,in[6],17,0xa8304613);STEP(F,b,c,d,a,in[7],22,0xfd469501);
  STEP(F,a,b,c,d,in[8],7,0x698098d8);STEP(F,d,a,b,c,in[9],12,0x8b44f7af);STEP(F,c,d,a,b,in[10],17,0xffff5bb1);STEP(F,b,c,d,a,in[11],22,0x895cd7be);
  STEP(F,a,b,c,d,in[12],7,0x6b901122);STEP(F,d,a,b,c,in[13],12,0xfd987193);STEP(F,c,d,a,b,in[14],17,0xa679438e);STEP(F,b,c,d,a,in[15],22,0x49b40821);
  STEP(G,a,b,c,d,in[1],5,0xf61e2562);STEP(G,d,a,b,c,in[6],9,0xc040b340);STEP(G,c,d,a,b,in[11],14,0x265e5a51);STEP(G,b,c,d,a,in[0],20,0xe9b6c7aa);
  STEP(G,a,b,c,d,in[5],5,0xd62f105d);STEP(G,d,a,b,c,in[10],9,0x02441453);STEP(G,c,d,a,b,in[15],14,0xd8a1e681);STEP(G,b,c,d,a,in[4],20,0xe7d3fbc8);
  STEP(G,a,b,c,d,in[9],5,0x21e1cde6);STEP(G,d,a,b,c,in[14],9,0xc33707d6);STEP(G,c,d,a,b,in[3],14,0xf4d50d87);STEP(G,b,c,d,a,in[8],20,0x455a14ed);
  STEP(G,a,b,c,d,in[13],5,0xa9e3e905);STEP(G,d,a,b,c,in[2],9,0xfcefa3f8);STEP(G,c,d,a,b,in[7],14,0x676f02d9);STEP(G,b,c,d,a,in[12],20,0x8d2a4c8a);
  STEP(H,a,b,c,d,in[5],4,0xfffa3942);STEP(H,d,a,b,c,in[8],11,0x8771f681);STEP(H,c,d,a,b,in[11],16,0x6d9d6122);STEP(H,b,c,d,a,in[14],23,0xfde5380c);
  STEP(H,a,b,c,d,in[1],4,0xa4beea44);STEP(H,d,a,b,c,in[4],11,0x4bdecfa9);STEP(H,c,d,a,b,in[7],16,0xf6bb4b60);STEP(H,b,c,d,a,in[10],23,0xbebfbc70);
  STEP(H,a,b,c,d,in[13],4,0x289b7ec6);STEP(H,d,a,b,c,in[0],11,0xeaa127fa);STEP(H,c,d,a,b,in[3],16,0xd4ef3085);STEP(H,b,c,d,a,in[6],23,0x04881d05);
  STEP(H,a,b,c,d,in[9],4,0xd9d4d039);STEP(H,d,a,b,c,in[12],11,0xe6db99e5);STEP(H,c,d,a,b,in[15],16,0x1fa27cf8);STEP(H,b,c,d,a,in[2],23,0xc4ac5665);
  STEP(I,a,b,c,d,in[0],6,0xf4292244);STEP(I,d,a,b,c,in[7],10,0x432aff97);STEP(I,c,d,a,b,in[14],15,0xab9423a7);STEP(I,b,c,d,a,in[5],21,0xfc93a039);
  STEP(I,a,b,c,d,in[12],6,0x655b59c3);STEP(I,d,a,b,c,in[3],10,0x8f0ccc92);STEP(I,c,d,a,b,in[10],15,0xffeff47d);STEP(I,b,c,d,a,in[1],21,0x85845dd1);
  STEP(I,a,b,c,d,in[8],6,0x6fa87e4f);STEP(I,d,a,b,c,in[15],10,0xfe2ce6e0);STEP(I,c,d,a,b,in[6],15,0xa3014314);STEP(I,b,c,d,a,in[13],21,0x4e0811a1);
  STEP(I,a,b,c,d,in[4],6,0xf7537e82);STEP(I,d,a,b,c,in[11],10,0xbd3af235);STEP(I,c,d,a,b,in[2],15,0x2ad7d2bb);STEP(I,b,c,d,a,in[9],21,0xeb86d391);
  buf[0]+=a;buf[1]+=b;buf[2]+=c;buf[3]+=d;
}
static void md5_compress1(uint32_t*buf,const uint8_t*in,long n){
  uint8_t txtc[64]; uint32_t w[16];
  for(long i=0;i<n;){ long k=n-i; if(k>64)k=64; memcpy(txtc,in+i,k); memset(txtc+k,0,64-k);
    for(int j=0;j<16;j++) w[j]=txtc[4*j]|(txtc[4*j+1]<<8)|(txtc[4*j+2]<<16)|((uint32_t)txtc[4*j+3]<<24);
    md5c(buf,w); i+=k; }
}
static const uint32_t DT[16]={744663023UL,1011602954UL,3163087192UL,3383838527UL,3305324122UL,3197458079UL,2266495600UL,2760303563UL,346234297UL,1919920720UL,1896169861UL,2192176675UL,2027150322UL,2090160759UL,2134858730UL,1131796244UL};
typedef struct { uint8_t S[256]; uint8_t x,y; } rc4;
static void prepare_key(const uint8_t*k,long kl,rc4*key){ for(int i=0;i<256;i++)key->S[i]=i; key->x=key->y=0; uint8_t j=0; long idx=0;
  for(int i=0;i<256;i++){ j=j+key->S[i]+k[idx]; uint8_t t=key->S[i];key->S[i]=key->S[j];key->S[j]=t; if(++idx==kl)idx=0; } }
static void arc4(uint8_t*b,long n,rc4*key){ uint8_t x=key->x,y=key->y; for(long i=0;i<n;i++){ x++; uint8_t sx=key->S[x]; y+=sx; uint8_t sy=key->S[y]; key->S[y]=sx; key->S[x]=sy; b[i]=key->S[(uint8_t)(sx+sy)]; } key->x=x;key->y=y; }
static void setseed(uint64_t s,rc4*key){
  uint8_t txt[8+64]; long nb=0; uint64_t v=s; while(v){nb++;v>>=8;}
  for(long i=0;i<nb;i++) txt[i]=(s>>(8*i))&255;
  for(int i=0;i<16;i++){ txt[nb+4*i]=DT[i]&255; txt[nb+4*i+1]=(DT[i]>>8)&255; txt[nb+4*i+2]=(DT[i]>>16)&255; txt[nb+4*i+3]=(DT[i]>>24)&255; }
  uint32_t buf[4]={0x67452301,0xefcdab89,0x98badcfe,0x10325476}; uint8_t sb[256];
  for(int i=0;i<16;i++){ md5_compress1(buf,txt,nb+64); for(int j=0;j<4;j++){ sb[16*i+4*j]=buf[j]&255; sb[16*i+4*j+1]=(buf[j]>>8)&255; sb[16*i+4*j+2]=(buf[j]>>16)&255; sb[16*i+4*j+3]=(buf[j]>>24)&255; } }
  prepare_key(sb,256,key); arc4(sb,256,key);
}
int main(int argc,char**argv){
  for(int i=0;i<10;i++){ uint8_t s[20]; for(int k=0;k<20;k++){unsigned b; sscanf(SEEDS[i]+2*k,"%2x",&b); s[k]=b;} addt(s); }
  uint64_t lo=strtoull(argv[1],0,10),hi=strtoull(argv[2],0,10); long depth=atol(argv[3]);
  uint8_t *buf=malloc(depth+64); rc4 key;
  if(argc>4){ setseed(424242,&key); arc4(buf,1000,&key); addt(buf+300); }   // control: NTL seed 424242, bytes 300..319
  for(uint64_t s=lo;s<hi;s++){
    setseed(s,&key); arc4(buf,depth,&key); scanbuf(buf,depth,"ntl-arc4",s);
    // RandomLen(160): top bit set on byte 19 -> check variant with bit 7 of each window's last byte forced; handled by also scanning with that bit cleared in targets? simpler: compare windows with byte19 |= 0x80 mask
    for(long o=0;o+20<=depth;o+=20){ uint8_t w[20]; memcpy(w,buf+o,20); w[19]|=0x80; if(BN[w[0]]) scanbuf(w,20,"ntl-arc4-RandomLen160",s); }
  }
  printf("done %llu..%llu depth %ld hits %ld\n",(unsigned long long)lo,(unsigned long long)hi,depth,hits);
}
