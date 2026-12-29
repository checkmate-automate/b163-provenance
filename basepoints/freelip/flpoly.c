// FreeLIP sweep, binary curves, polynomial-reduction variant: window of L limbs read as a polynomial over GF(2) and reduced mod the field polynomial.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <gmp.h>
typedef unsigned __int128 u128;
static const u128 MM=(((u128)1)<<107)-1; static u128 A;
static inline u128 mulmod(u128 a,u128 b){uint64_t a0=(uint64_t)a,b0=(uint64_t)b,a1=(uint64_t)(a>>64),b1=(uint64_t)(b>>64);u128 p00=(u128)a0*b0,p01=(u128)a0*b1+(u128)a1*b0,p11=(u128)a1*b1;u128 r=p00&MM;r+=p00>>107;u128 t=p01;r+=(t<<64)&MM;r+=t>>43;u128 u=p11<<21;r+=u&MM;r+=u>>107;r=(r&MM)+(r>>107);r=(r&MM)+(r>>107);if(r>=MM)r-=MM;return r;}
#define NOUT 760
static const int MS[5]={163,233,283,409,571};
static const char*FS[5]={"800000000000000000000000000000000000000c9","20000000000000000000000000000000000000004000000000000000001","800000000000000000000000000000000000000000000000000000000000000000010a1",
 "2000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001",
 "80000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000425"};
static uint32_t out[NOUT];
int main(int argc,char**argv){ A=1;for(int i=0;i<121;i++)A=mulmod(A,3);
  uint64_t s0=strtoull(argv[1],0,10),s1=strtoull(argv[2],0,10);
  mpz_t F[5]; for(int k=0;k<5;k++)mpz_init_set_str(F[k],FS[k],16);
  // targets
  FILE*f=fopen("targets.txt","r"); char cn[32],tag[16],bas[8],hex[200]; int NT=0; mpz_t T[400]; char N[400][48]; int Tm[400];
  while(fscanf(f,"%31s %15s %7s %199s",cn,tag,bas,hex)==4){mpz_init_set_str(T[NT],hex,16);Tm[NT]=atoi(cn+4);snprintf(N[NT],48,"%s.%s.%s",cn,tag,bas);NT++;} fclose(f);
  mpz_t w,r,sh; mpz_inits(w,r,sh,NULL); long hits=0,cands=0;
  if(argc>3 && !strcmp(argv[3],"--control")){ // plant: window L=7 ending at 50 of seed 999 reduced mod f163
    u128 st=999; for(int i=0;i<NOUT;i++){st=mulmod(st,A); out[i]=(uint32_t)(st&((1u<<26)-1));}
    mpz_set_ui(w,0); for(int j=44;j<=50;j++){mpz_mul_2exp(w,w,26); mpz_add_ui(w,w,out[j]);} mpz_set(r,w);
    while((int)mpz_sizeinbase(r,2)>163){int d=mpz_sizeinbase(r,2)-1-163; mpz_mul_2exp(sh,F[0],d); mpz_xor(r,r,sh);} mpz_init_set(T[NT],r); Tm[NT]=163; snprintf(N[NT],48,"CONTROL.poly.seed999"); NT++; }
  for(uint64_t seed=s0;seed<s1;seed++){ u128 st=seed; for(int i=0;i<NOUT;i++){st=mulmod(st,A); out[i]=(uint32_t)(st&((1u<<26)-1));}
    for(int k=0;k<5;k++){ int m=MS[k]; for(int v=0;v<2;v++){ int L=(m+25)/26+v; mpz_set_ui(w,0);
      for(int i=0;i<NOUT;i++){ mpz_mul_2exp(w,w,26); mpz_add_ui(w,w,out[i]); if(i>=L)mpz_fdiv_r_2exp(w,w,26*L); if(i<L-1)continue;
        mpz_set(r,w); while((int)mpz_sizeinbase(r,2)>m){ int d=mpz_sizeinbase(r,2)-1-m; mpz_mul_2exp(sh,F[k],d); mpz_xor(r,r,sh);} cands++;
        for(int t=0;t<NT;t++) if(Tm[t]==m && mpz_cmp(r,T[t])==0){printf("HIT poly seed=%llu window_end=%d L=%d m=%d target=%s\n",(unsigned long long)seed,i,L,m,N[t]);hits++;} } } } }
  printf("poly done %llu..%llu cands=%ld hits=%ld\n",(unsigned long long)s0,(unsigned long long)s1,cands,hits); return 0; }
