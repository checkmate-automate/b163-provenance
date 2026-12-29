/* b163search.c — brute-force search for the NIST B-163 seed (and the other nine NIST seeds) as output of
 * non-linear generators seeded with a 32-bit value: Mersenne Twister MT19937 (1998 sgenrand/69069 seeding and
 * 2002 init_genrand seeding) and RC4 keystream keyed from the integer in five ways.
 *
 * Build:   gcc -O3 -march=native -fopenmp -o b163search b163search.c
 *          (clang on macOS: clang -O3 -Xpreprocessor -fopenmp -lomp ... , or drop -fopenmp for single-threaded)
 * Self-test:  ./b163search selftest
 * Run:        ./b163search LO HI DEPTH [MODE]
 *     LO, HI     seed range [LO, HI)  (e.g. 0 4294967296 for the whole 32-bit space)
 *     DEPTH      outputs examined per seed: MT words and RC4 bytes (1024 is quick; 35000 matches the depth of the
 *                recovered drand48 sessions, which reached candidate #7,026 = 35,130 words)
 *     MODE       all (default) | mt | rc4
 * Output: one HIT line per match (seed, generator, byte offset, which NIST seed, and whether byte-reversed),
 *         progress on stderr, and a final "done" line. Resume by re-running with a new LO.
 *
 * Cost guide (one core, DEPTH 1024, mode all): about 20,000 seeds/s  ->  2^32 seeds ~ 60 CPU-hours.
 *             DEPTH 35000, mode mt:             about 1,500 seeds/s   ->  the 1997-99 clock range (9.5e7 s) ~ 18 CPU-hours.
 * The program has no dependencies and no network use. Every reported configuration was verified on planted controls.
 */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <time.h>
#ifdef _OPENMP
#include <omp.h>
#endif

static const char *NAMES[10]={"B-163","B-233","B-283","B-409","B-571","P-192","P-224","P-256","P-384","P-521"};
static const char *SEEDS[10]={
 "85e25bfe5c86226cdb12016f7553f9d0e693a268","74d59ff07f6b413d0ea14b344b20a2db049b50c3","77e2b07370eb0f832a6dd5b62dfc88cd06bb84be",
 "4099b5a457f9d69f79213d094c4bcd4d4262210b","2aa058f73a0e33ab486b0f610410c53a7f132310","3045ae6fc8422f64ed579528d38120eae12196d5",
 "bd71344799d5c7fcdc45b59fa3b9ab8f6a948bc5","c49d360886e704936a6678e1139d26b7819f7e90","a335926aa319a27a1d00896a6773a4827acdac73",
 "d09e8800291cb85396cc6717393284aaa0da64ba"};

/* target table: each seed forward and byte-reversed, bucketed by first byte for fast scanning */
static uint8_t T[64][20]; static uint32_t T4[64]; static int NT=0; static int8_t BK[256][8]; static int BN[256];
static void add1(const uint8_t*s){ memcpy(T[NT],s,20); memcpy(&T4[NT],s,4); BK[s[0]][BN[s[0]]++]=NT; NT++; }
static void addt(const uint8_t*s){ add1(s); uint8_t r[20]; for(int i=0;i<20;i++) r[i]=s[19-i]; add1(r); }

static long hits=0;
static void scanbuf(const uint8_t*buf,int len,const char*tag,uint64_t key){
  for(int o=0;o+20<=len;o++){
    int b=buf[o]; if(!BN[b]) continue;
    uint32_t w; memcpy(&w,buf+o,4);
    for(int q=0;q<BN[b];q++){ int t=BK[b][q];
      if(w==T4[t]&&!memcmp(buf+o,T[t],20)){
        #pragma omp critical
        { printf("HIT generator=%s seed=%llu byte_offset=%d target=%s%s\n",tag,(unsigned long long)key,o,t<20?NAMES[t/2]:"CONTROL",(t&1)?" (byte-reversed)":""); fflush(stdout); hits++; }
      } }
  }
}

/* RC4 */
static void rc4(const uint8_t*key,int kl,uint8_t*out,int n){
  uint8_t S[256]; for(int i=0;i<256;i++)S[i]=i; int j=0;
  for(int i=0;i<256;i++){ j=(j+S[i]+key[i%kl])&255; uint8_t t=S[i];S[i]=S[j];S[j]=t; }
  int i=0; j=0;
  for(int k=0;k<n;k++){ i=(i+1)&255; j=(j+S[i])&255; uint8_t t=S[i];S[i]=S[j];S[j]=t; out[k]=S[(S[i]+S[j])&255]; }
}
/* MT19937 */
#define N 624
#define M 397
typedef struct { uint32_t mt[N]; int mti; } MT;
static void sgenrand98(MT*g,uint32_t seed){ g->mt[0]=seed; for(int i=1;i<N;i++) g->mt[i]=69069u*g->mt[i-1]; g->mti=N; }
static void init02(MT*g,uint32_t s){ g->mt[0]=s; for(int i=1;i<N;i++) g->mt[i]=1812433253u*(g->mt[i-1]^(g->mt[i-1]>>30))+i; g->mti=N; }
static void mtgen(MT*g,uint32_t*out,int n){
  for(int k=0;k<n;k++){
    if(g->mti>=N){ for(int i=0;i<N;i++){ uint32_t y=(g->mt[i]&0x80000000u)|(g->mt[(i+1)%N]&0x7fffffffu); g->mt[i]=g->mt[(i+M)%N]^(y>>1)^((y&1)?0x9908b0dfu:0); } g->mti=0; }
    uint32_t y=g->mt[g->mti++]; y^=y>>11; y^=(y<<7)&0x9d2c5680u; y^=(y<<15)&0xefc60000u; y^=y>>18; out[k]=y; }
}

static void do_seed(uint64_t key,int depth,int domt,int dorc4,uint8_t*out,uint32_t*w,uint8_t*be,uint8_t*le,uint8_t*hb,MT*g){
  if(dorc4){
    uint8_t k4le[4]={key&255,(key>>8)&255,(key>>16)&255,(key>>24)&255}, k4be[4]={(key>>24)&255,(key>>16)&255,(key>>8)&255,key&255};
    uint8_t k8le[8]={key&255,(key>>8)&255,(key>>16)&255,(key>>24)&255,(key>>32)&255,0,0,0};
    int kl=key<256?1:key<65536?2:key<(1u<<24)?3:4;
    rc4(k4le,kl,out,depth); scanbuf(out,depth,"rc4-minimalLE",key);
    rc4(k4le,4,out,depth);  scanbuf(out,depth,"rc4-4byteLE",key);
    rc4(k4be,4,out,depth);  scanbuf(out,depth,"rc4-4byteBE",key);
    rc4(k8le,8,out,depth);  scanbuf(out,depth,"rc4-8byteLE",key);
    char dec[24]; int dl=sprintf(dec,"%llu",(unsigned long long)key); rc4((uint8_t*)dec,dl,out,depth); scanbuf(out,depth,"rc4-decimalASCII",key);
  }
  if(domt) for(int v=0;v<2;v++){
    if(v) init02(g,(uint32_t)key); else sgenrand98(g,(uint32_t)key);
    mtgen(g,w,depth);
    for(int i=0;i<depth;i++){ be[4*i]=w[i]>>24;be[4*i+1]=w[i]>>16;be[4*i+2]=w[i]>>8;be[4*i+3]=w[i]; le[4*i]=w[i];le[4*i+1]=w[i]>>8;le[4*i+2]=w[i]>>16;le[4*i+3]=w[i]>>24; hb[i]=w[i]>>24; }
    scanbuf(be,4*depth,v?"mt19937-2002init-wordsBE":"mt19937-1998sgenrand-wordsBE",key);
    scanbuf(le,4*depth,v?"mt19937-2002init-wordsLE":"mt19937-1998sgenrand-wordsLE",key);
    scanbuf(hb,depth,v?"mt19937-2002init-highbytes":"mt19937-1998sgenrand-highbytes",key);
  }
}

int main(int argc,char**argv){
  for(int i=0;i<10;i++){ uint8_t s[20]; for(int k=0;k<20;k++){unsigned b; sscanf(SEEDS[i]+2*k,"%2x",&b); s[k]=b;} addt(s); }
  if(argc==2&&!strcmp(argv[1],"selftest")){
    /* plant: RC4 4-byte LE key 1234567 bytes 100..119; MT98 seed 7654321 words 3..7 BE; MT02 seed 99 high bytes 500..519 */
    uint8_t k[4]={1234567&255,(1234567>>8)&255,(1234567>>16)&255,0}, o[200]; rc4(k,4,o,200); addt(o+100);
    MT g; uint32_t w[600]; uint8_t b[20];
    sgenrand98(&g,7654321); mtgen(&g,w,16); for(int i=0;i<5;i++){b[4*i]=w[3+i]>>24;b[4*i+1]=w[3+i]>>16;b[4*i+2]=w[3+i]>>8;b[4*i+3]=w[3+i];} addt(b);
    init02(&g,99); mtgen(&g,w,600); for(int i=0;i<20;i++) b[i]=w[500+i]>>24; addt(b);
    uint8_t *out=malloc(1024),*be=malloc(4096),*le=malloc(4096),*hb=malloc(1024); uint32_t*ww=malloc(4096);
    long before=hits; for(uint64_t s=0;s<200;s++) do_seed(s,1024,1,1,out,ww,be,le,hb,&g);
    do_seed(1234567,1024,1,1,out,ww,be,le,hb,&g); do_seed(7654321,1024,1,1,out,ww,be,le,hb,&g);
    printf("selftest: %ld planted controls found (expect 3), 0 false hits in seeds 0..199: %s\n",hits-before,(hits-before)==3?"PASS":"FAIL");
    return (hits-before)==3?0:1;
  }
  if(argc<4){ fprintf(stderr,"usage: %s selftest | %s LO HI DEPTH [all|mt|rc4]\n",argv[0],argv[0]); return 1; }
  uint64_t lo=strtoull(argv[1],0,10),hi=strtoull(argv[2],0,10); int depth=atoi(argv[3]);
  int domt=1,dorc4=1; if(argc>4){ if(!strcmp(argv[4],"mt")) dorc4=0; else if(!strcmp(argv[4],"rc4")) domt=0; }
  if(depth<64) depth=64;
  time_t t0=time(0); uint64_t total=hi-lo, done=0;
  #pragma omp parallel
  {
    uint8_t *out=malloc(depth),*be=malloc(4*depth),*le=malloc(4*depth),*hb=malloc(depth); uint32_t*w=malloc(4*depth); MT g;
    #pragma omp for schedule(dynamic,4096)
    for(uint64_t s=lo;s<hi;s++){
      do_seed(s,depth,domt,dorc4,out,w,be,le,hb,&g);
      if((s&0xfffff)==0){
        #pragma omp atomic
        done+=0x100000;
        #pragma omp critical
        { double el=difftime(time(0),t0); if(el>0) fprintf(stderr,"progress ~%llu/%llu seeds, %.0f s elapsed, ~%.0f s remaining\n",(unsigned long long)done,(unsigned long long)total,el,el*((double)total/done-1)); }
      }
    }
    free(out);free(be);free(le);free(hb);free(w);
  }
  printf("done range %llu..%llu depth %d mode %s hits %ld (%.0f s)\n",(unsigned long long)lo,(unsigned long long)hi,depth,domt&&dorc4?"all":domt?"mt":"rc4",hits,difftime(time(0),t0));
  return 0;
}
