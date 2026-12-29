// Wide FreeLIP (zrandom) sweep for the NIST binary base points and P-224..P-521.
// Generator as reproduced by Anthropic: state = state*A mod (2^107-1), A = 3^121 mod M, output = low 26 bits; seed = state.
// Modes: "bin": for every seed in [s0,s1) and every contiguous window of L limbs (L = ceil(m/26) and ceil(m/26)+1) at every offset < NOUT,
//        candidates = low m bits, high m bits (and, with -poly, the window reduced mod the field polynomial); compared with the 184 targets
//        (Gx, Gy, half- and quarter-point coordinates of the ten NIST binary curves, polynomial and normal basis) by a low-64-bit table + full check.
//        "prime": window mod p compared with Gx of P-224/256/384/521 (and P-192 as control: seed 20000, discard 7, L=9 -> try 2).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <gmp.h>
typedef unsigned __int128 u128;
static const u128 MM=(((u128)1)<<107)-1;
static u128 A;
static inline u128 mulmod(u128 a,u128 b){ // a,b < 2^107
  uint64_t a0=(uint64_t)a, b0=(uint64_t)b; uint64_t a1=(uint64_t)(a>>64), b1=(uint64_t)(b>>64); // a1,b1 < 2^43
  u128 p00=(u128)a0*b0, p01=(u128)a0*b1+(u128)a1*b0, p11=(u128)a1*b1; // a*b = p00 + p01<<64 + p11<<128
  // fold: 2^128 = 2^21 mod M ; 2^64 stays. Compute r = p00 + (p01<<64) + (p11<<21) with carries folded mod M (2^107 = 1)
  u128 r=p00 & MM; r+= p00>>107;
  u128 t=p01; // t<2^108; t<<64: bits 64..172 -> split: low part (t << 64) & MM ; high part t >> 43 (bits >=107) each 2^107 = 1
  r+= (t<<64)&MM; r+= t>>43;
  u128 u=p11<<21; r+= u&MM; r+= u>>107;
  r=(r&MM)+(r>>107); r=(r&MM)+(r>>107); if(r>=MM) r-=MM; return r; }
#define NOUT 760
static int NT; static uint64_t Tlo[400]; static int Tm[400]; static char Tname[400][48]; static mpz_t Tval[400];
#define HB 4096
static int16_t H[HB]; // low-64 table: index by (lo>>7)&(HB-1)? use multiplicative hash
static inline int hidx(uint64_t lo){return (int)((lo*0x9E3779B97F4A7C15ULL)>>52);}
static void addT(uint64_t lo,int i){int h=hidx(lo); while(H[h]>=0){h=(h+1)&(HB-1);} H[h]=i;}
static int lookup(uint64_t lo,int m){int h=hidx(lo); while(H[h]>=0){int i=H[h]; if(Tlo[i]==lo && (m<0||Tm[i]==m)) return i; h=(h+1)&(HB-1);} return -1;}
static const int MS[5]={163,233,283,409,571};
static uint32_t out[NOUT];
static long hits=0;
static void fullcheck(uint64_t seed,int endi,int L,int m,int variant,int ti){
  // rebuild the window as mpz and verify exactly
  mpz_t w; mpz_init(w); for(int j=endi-L+1;j<=endi;j++){mpz_mul_2exp(w,w,26); mpz_add_ui(w,w,out[j]);}
  mpz_t c; mpz_init(c);
  if(variant==0){ mpz_fdiv_r_2exp(c,w,m);} else if(variant==1){ mpz_fdiv_q_2exp(c,w,26*L-m);} 
  if(mpz_cmp(c,Tval[ti])==0){ printf("HIT seed=%llu window_end=%d L=%d m=%d variant=%s target=%s\n",(unsigned long long)seed,endi,L,m,variant==0?"low":"high",Tname[ti]); hits++; }
  mpz_clear(w); mpz_clear(c); }
int main(int argc,char**argv){
  // A = 3^121 mod M
  A=1; for(int i=0;i<121;i++) A=mulmod(A,3);
  // sanity of mulmod against GMP
  { mpz_t a,b,M; mpz_inits(a,b,M,NULL); mpz_ui_pow_ui(M,2,107); mpz_sub_ui(M,M,1); mpz_set_ui(a,3); mpz_powm_ui(a,a,121,M); char*s=mpz_get_str(NULL,16,a);
    char buf[64]; snprintf(buf,64,"%llx%016llx",(unsigned long long)(A>>64),(unsigned long long)A); // crude compare via value
    mpz_set_str(b,buf,16); if(mpz_cmp(a,b)!=0){fprintf(stderr,"mulmod/A mismatch %s vs %s\n",s,buf);return 2;} }
  const char*mode=argv[1]; uint64_t s0=strtoull(argv[2],0,10), s1=strtoull(argv[3],0,10);
  if(!strcmp(mode,"prime")){
    const char*PN[10]={"P-192","P-224","P-256","P-384","P-521","prime192v2","prime192v3","prime239v1","prime239v2","prime239v3"};
    const char*PS[10]={"fffffffffffffffffffffffffffffffeffffffffffffffff","ffffffffffffffffffffffffffffffff000000000000000000000001",
      "ffffffff00000001000000000000000000000000ffffffffffffffffffffffff",
      "fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffeffffffff0000000000000000ffffffff",
      "1ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff",
      "fffffffffffffffffffffffffffffffeffffffffffffffff","fffffffffffffffffffffffffffffffeffffffffffffffff",
      "7fffffffffffffffffffffff7fffffffffff8000000000007fffffffffff","7fffffffffffffffffffffff7fffffffffff8000000000007fffffffffff","7fffffffffffffffffffffff7fffffffffff8000000000007fffffffffff"};
    const char*GX[10]={"188da80eb03090f67cbf20eb43a18800f4ff0afd82ff1012","b70e0cbd6bb4bf7f321390b94a03c1d356c21122343280d6115c1d21",
      "6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296",
      "aa87ca22be8b05378eb1c71ef320ad746e1d3b628ba79b9859f741e082542a385502f25dbf55296c3a545e3872760ab7",
      "c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66",
      "eea2bae7e1497842f2de7769cfe9c989c072ad696f48034a","7d29778100c65a1da1783716588dce2b8b4aee8e228f1896",
      "0ffa963cdca8816ccc33b8642bedf905c3d358573d3f27fbbd3b3cb9aaaf","38af09d98727705120c921bb5e9e26296a3cdcf2f35757a0eafd87b830e7","6768ae8e18bb92cfcf005c949aa2c6d94853d0e660bbf854b1c9505fe95a"};
    mpz_t p[10],gx[10],w[2],x; for(int i=0;i<10;i++){mpz_init_set_str(p[i],PS[i],16); mpz_init_set_str(gx[i],GX[i],16);} mpz_inits(w[0],w[1],x,NULL);
    for(uint64_t seed=s0;seed<s1;seed++){ u128 st=seed; for(int i=0;i<NOUT;i++){st=mulmod(st,A); out[i]=(uint32_t)(st&((1u<<26)-1));}
      for(int c=0;c<10;c++){ int bits=mpz_sizeinbase(p[c],2); int Lc=(bits+25)/26; 
        for(int v=0;v<2;v++){ int L=Lc+v; mpz_set_ui(w[v],0);
          for(int i=0;i<NOUT;i++){ mpz_mul_2exp(w[v],w[v],26); mpz_add_ui(w[v],w[v],out[i]); if(i>=L) mpz_fdiv_r_2exp(w[v],w[v],26*L);
            if(i>=L-1){ mpz_mod(x,w[v],p[c]); if(mpz_cmp(x,gx[c])==0){printf("HIT %s seed=%llu window_end=%d L=%d (discard %d if first try)\n",PN[c],(unsigned long long)seed,i,L,i-L+1);hits++;} } } } } }
    printf("prime done %llu..%llu hits=%ld\n",(unsigned long long)s0,(unsigned long long)s1,hits); return 0; }
  // binary
  memset(H,-1,sizeof H); FILE*f=fopen("targets.txt","r"); char cn[32],tag[16],bas[8],hex[200]; NT=0;
  while(fscanf(f,"%31s %15s %7s %199s",cn,tag,bas,hex)==4){ mpz_init_set_str(Tval[NT],hex,16); int m=atoi(cn+4); Tm[NT]=m; snprintf(Tname[NT],48,"%s.%s.%s",cn,tag,bas);
    mpz_t lo; mpz_init(lo); mpz_fdiv_r_2exp(lo,Tval[NT],64); Tlo[NT]=mpz_get_ui(lo); mpz_clear(lo); addT(Tlo[NT],NT); NT++; }
  fclose(f);
  if(argc>4 && !strcmp(argv[4],"--control")){ // plant: target = low 163 bits of the L=7 window ending at output 100 of seed 777 (poly label)
    u128 st=777; for(int i=0;i<NOUT;i++){st=mulmod(st,A); out[i]=(uint32_t)(st&((1u<<26)-1));}
    mpz_t w; mpz_init(w); for(int j=94;j<=100;j++){mpz_mul_2exp(w,w,26); mpz_add_ui(w,w,out[j]);} mpz_init(Tval[NT]); mpz_fdiv_r_2exp(Tval[NT],w,163);
    Tm[NT]=163; snprintf(Tname[NT],48,"CONTROL.low163.seed777"); mpz_t lo; mpz_init(lo); mpz_fdiv_r_2exp(lo,Tval[NT],64); Tlo[NT]=mpz_get_ui(lo); addT(Tlo[NT],NT); NT++;
    // and a high-bits plant: top 233 bits of the L=10 window ending at 200 of seed 777
    mpz_set_ui(w,0); for(int j=191;j<=200;j++){mpz_mul_2exp(w,w,26); mpz_add_ui(w,w,out[j]);} mpz_init(Tval[NT]); mpz_fdiv_q_2exp(Tval[NT],w,27);
    Tm[NT]=233; snprintf(Tname[NT],48,"CONTROL.high233.seed777"); mpz_fdiv_r_2exp(lo,Tval[NT],64); Tlo[NT]=mpz_get_ui(lo); addT(Tlo[NT],NT); NT++; }
  fprintf(stderr,"%d targets\n",NT);
  // planted control: pretend target = low 163 bits of window ending at 100, L=7, seed 777 -> expect a hit when sweeping 777
  for(uint64_t seed=s0;seed<s1;seed++){ u128 st=seed; for(int i=0;i<NOUT;i++){st=mulmod(st,A); out[i]=(uint32_t)(st&((1u<<26)-1));}
    for(int i=4;i<NOUT;i++){
      uint64_t lo64=(((uint64_t)out[i-2])<<52)|(((uint64_t)out[i-1])<<26)|out[i];
      int ti=lookup(lo64,-1); if(ti>=0){ int m=Tm[ti]; for(int v=0;v<2;v++){int L=(m+25)/26+v; if(i>=L-1) fullcheck(seed,i,L,m,0,ti);} }
      u128 W=((u128)out[i-4]<<104)|((u128)out[i-3]<<78)|((u128)out[i-2]<<52)|((u128)out[i-1]<<26)|out[i];
      for(int k=0;k<5;k++){int m=MS[k]; for(int v=0;v<2;v++){int L=(m+25)/26+v; int s=26*L-m; if(i<L-1)continue; uint64_t hb=(uint64_t)(W>>s); int tj=lookup(hb,m); if(tj>=0) fullcheck(seed,i,L,m,1,tj);} }
    } }
  printf("bin done %llu..%llu hits=%ld\n",(unsigned long long)s0,(unsigned long long)s1,hits); return 0; }
