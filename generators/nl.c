// Non-linear generators: RC4 keystream (NTL-style keying) and MT19937 (1998 sgenrand 69069 and 2002 init_genrand).
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
static const char *SEEDS[10]={"85e25bfe5c86226cdb12016f7553f9d0e693a268","74d59ff07f6b413d0ea14b344b20a2db049b50c3","77e2b07370eb0f832a6dd5b62dfc88cd06bb84be","4099b5a457f9d69f79213d094c4bcd4d4262210b","2aa058f73a0e33ab486b0f610410c53a7f132310","3045ae6fc8422f64ed579528d38120eae12196d5","bd71344799d5c7fcdc45b59fa3b9ab8f6a948bc5","c49d360886e704936a6678e1139d26b7819f7e90","a335926aa319a27a1d00896a6773a4827acdac73","d09e8800291cb85396cc6717393284aaa0da64ba"};
static uint8_t T[64][20]; static uint32_t T4[64]; static int NT=0; static int8_t BK[256][8]; static int BN[256];
static void add1(const uint8_t*s){ memcpy(T[NT],s,20); T4[NT]=*(uint32_t*)s; BK[s[0]][BN[s[0]]++]=NT; NT++; }
static void addt(const uint8_t*s){ add1(s); uint8_t r[20]; for(int i=0;i<20;i++) r[i]=s[19-i]; add1(r); }
static long hits=0;
static void scanbuf(const uint8_t*buf,int len,const char*tag,uint64_t key){
  for(int o=0;o+20<=len;o++){ int b=buf[o]; if(!BN[b]) continue; uint32_t w=*(uint32_t*)(buf+o); for(int q=0;q<BN[b];q++){ int t=BK[b][q]; if(w==T4[t]&&!memcmp(buf+o,T[t],20)){ printf("HIT %s key %llu offset %d target %d%s\n",tag,(unsigned long long)key,o,t/2,t&1?" (reversed)":""); fflush(stdout); hits++; } } }
}
// RC4
static void rc4(const uint8_t*key,int kl,uint8_t*out,int n){
  uint8_t S[256]; for(int i=0;i<256;i++)S[i]=i; int j=0;
  for(int i=0;i<256;i++){ j=(j+S[i]+key[i%kl])&255; uint8_t t=S[i];S[i]=S[j];S[j]=t; }
  int i=0; j=0; for(int k=0;k<n;k++){ i=(i+1)&255; j=(j+S[i])&255; uint8_t t=S[i];S[i]=S[j];S[j]=t; out[k]=S[(S[i]+S[j])&255]; }
}
// MT19937
#define N 624
#define Mm 397
static uint32_t mt[N];
static void sgenrand98(uint32_t seed){ mt[0]=seed; for(int i=1;i<N;i++) mt[i]=69069*mt[i-1]; }
static void init02(uint32_t s){ mt[0]=s; for(int i=1;i<N;i++) mt[i]=1812433253u*(mt[i-1]^(mt[i-1]>>30))+i; }
static void mtgen(uint32_t*out,int n){
  int mti=N; for(int k=0;k<n;k++){
    if(mti>=N){ for(int i=0;i<N;i++){ uint32_t y=(mt[i]&0x80000000u)|(mt[(i+1)%N]&0x7fffffffu); mt[i]=mt[(i+Mm)%N]^(y>>1)^((y&1)?0x9908b0dfu:0); } mti=0; }
    uint32_t y=mt[mti++]; y^=y>>11; y^=(y<<7)&0x9d2c5680u; y^=(y<<15)&0xefc60000u; y^=y>>18; out[k]=y; }
}
int main(int argc,char**argv){
  for(int i=0;i<10;i++){ uint8_t s[20]; for(int k=0;k<20;k++){unsigned b; sscanf(SEEDS[i]+2*k,"%2x",&b); s[k]=b;} addt(s); }
  uint64_t lo=strtoull(argv[1],0,10),hi=strtoull(argv[2],0,10); int ctl=argc>3;
  if(ctl){ // plant: RC4 key=4-byte LE of 1234567, bytes 100..119 ; MT98 seed 7654321 words 3..7 BE
    uint8_t k[4]={1234567&255,(1234567>>8)&255,(1234567>>16)&255,0}, o[200]; rc4(k,4,o,200); addt(o+100);
    sgenrand98(7654321); uint32_t w[16]; mtgen(w,16); uint8_t b[20]; for(int i=0;i<5;i++){b[4*i]=w[3+i]>>24;b[4*i+1]=w[3+i]>>16;b[4*i+2]=w[3+i]>>8;b[4*i+3]=w[3+i];} addt(b);
  }
  static uint8_t out[4096]; static uint32_t w[2048]; static uint8_t be[8192],le[8192],hb[2048];
  for(uint64_t key=lo;key<hi;key++){
    uint8_t k4le[4]={key&255,(key>>8)&255,(key>>16)&255,(key>>24)&255}, k4be[4]={(key>>24)&255,(key>>16)&255,(key>>8)&255,key&255};
    uint8_t k8le[8]={key&255,(key>>8)&255,(key>>16)&255,(key>>24)&255,(key>>32)&255,0,0,0};
    int kl=key<256?1:key<65536?2:key<(1u<<24)?3:4;           // NTL-style minimal little-endian key
    rc4(k4le,kl,out,512); scanbuf(out,512,"rc4-minLE",key);
    rc4(k4le,4,out,512);  scanbuf(out,512,"rc4-4LE",key);
    rc4(k4be,4,out,512);  scanbuf(out,512,"rc4-4BE",key);
    rc4(k8le,8,out,1024);  scanbuf(out,1024,"rc4-8LE",key);
    char dec[24]; int dl=sprintf(dec,"%llu",(unsigned long long)key); rc4((uint8_t*)dec,dl,out,512); scanbuf(out,512,"rc4-decimal",key);
    for(int v=0;v<2;v++){
      if(v) init02((uint32_t)key); else sgenrand98((uint32_t)key);
      mtgen(w,1024);
      for(int i=0;i<1024;i++){ be[4*i]=w[i]>>24;be[4*i+1]=w[i]>>16;be[4*i+2]=w[i]>>8;be[4*i+3]=w[i]; le[4*i]=w[i];le[4*i+1]=w[i]>>8;le[4*i+2]=w[i]>>16;le[4*i+3]=w[i]>>24; hb[i]=w[i]>>24; }
      scanbuf(be,4096,v?"mt02-BE":"mt98-BE",key); scanbuf(le,4096,v?"mt02-LE":"mt98-LE",key); scanbuf(hb,1024,v?"mt02-highbyte":"mt98-highbyte",key);
    }
  }
  printf("done %llu..%llu hits %ld\n",(unsigned long long)lo,(unsigned long long)hi,hits);
}
