// Skipjack as a seed generator. For each key in a structured key set (both byte orders) and each mode
//   CTR: blocks E(ctr), E(ctr+1), E(ctr+2) for ctr in [0,CMAX) with 64-bit BE and LE counters,
//   OFB: chain from IV in {0, key-derived} up to CMAX blocks,  CBC-encrypt of zeros,
// the keystream is scanned for any 18-byte window (byte-aligned) equal to the first 18 bytes of the B-163 seed in five
// orientations, or of the KEA q / FIPS 186 App.5 SEED. Verified Skipjack core (spec trace + SP 800-17 vectors).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "ftable.h"
static uint16_t G(int k,uint16_t w,const unsigned char*key){unsigned g1=w>>8,g2=w&0xff;for(int j=0;j<4;j++){unsigned cv=key[(4*k+j)%10];unsigned n=g1^F[g2^cv];g1=g2;g2=n;}return (g1<<8)|g2;}
static void enc(const unsigned char*in,unsigned char*out,const unsigned char*key){uint16_t w[4];for(int i=0;i<4;i++)w[i]=(in[2*i]<<8)|in[2*i+1];
 for(int k=0;k<32;k++){unsigned c=k+1;uint16_t g=G(k,w[0],key);uint16_t n[4]; if((k/8)%2==0){n[0]=g^w[3]^c;n[1]=g;n[2]=w[1];n[3]=w[2];}else{n[0]=w[3];n[1]=g;n[2]=w[0]^w[1]^c;n[3]=w[2];} memcpy(w,n,8);}
 for(int i=0;i<4;i++){out[2*i]=w[i]>>8;out[2*i+1]=w[i];}}
static unsigned char TG[16][20]; static int NT=0; static uint64_t Tlo[16];
static long hits=0;
static inline void scan(const unsigned char*buf,int len,const char*what,int ki,long c){ // all 18-byte windows
  for(int o=0;o+18<=len;o++){ uint64_t lo; memcpy(&lo,buf+o,8); for(int t=0;t<NT;t++) if(lo==Tlo[t] && !memcmp(buf+o,TG[t],18)){printf("HIT %s key#%d ctr=%ld offset=%d target=%d\n",what,ki,c,o,t);hits++;} } }
int main(int argc,char**argv){ long CMAX=atol(argv[1]); int control=(argc>2);
  const char*T[]={"85e25bfe5c86226cdb12016f7553f9d0e693a268","68a293e6d0f953756f0112db6c22865cfe5be285","1645c9670b9fcaaef68048db3644613a7fda47a1","a147da7f3a6144d3b84806f6efac9fb0e6c94516","58e2b5efc568622cbd21f0f65735f90d6e392a86",
    "97ad85fd2b371ed069818ab3c6ee8773d9db029d","d5014e4b60ef2ba8b6211b4062ba3224e0427dd3"};
  for(int t=0;t<7;t++){for(int i=0;i<20;i++){unsigned b;sscanf(T[t]+2*i,"%2x",&b);TG[t][i]=b;} memcpy(&Tlo[t],TG[t],8); NT++;}
  // key set
  static unsigned char K[8000][10]; int NK=0;
  const char*fixed[]={"00000000000000000000","ffffffffffffffffffff","00998877665544332211","11223344556677889900","72f1a87e92824198ab0b","0bab9841 92 7ea8f172","0123456789abcdef0123","0102030405060708090a","80000000000000000000","00000000000000000080"};
  for(int i=0;i<10;i++){char h[24];int n=0;for(const char*p=fixed[i];*p;p++)if(*p!=' ')h[n++]=*p;h[n]=0;if(n!=20)continue;for(int j=0;j<10;j++){unsigned b;sscanf(h+2*j,"%2x",&b);K[NK][j]=b;}NK++;}
  for(int v=0;v<256;v++){memset(K[NK],v,10);NK++;}                       // repeated byte
  for(int b=0;b<80;b++){memset(K[NK],0,10);K[NK][b/8]=0x80>>(b%8);NK++;}  // single bit
  const char*words[]={"Jerry","JERRY","jerry","Solinas","Jerry Solinas","Bob","Bob Jerry","Jerry Bob","SKIPJACK","Skipjack","skipjack","NSA","Fortezza","FORTEZZA","Capstone","Clipper","Tessera","KEA","raise","Give Jerry a raise","NIST","Curves","B-163","B163","Seed","SEED","password","secret","Mykotronx","Fortezza Plus"};
  for(int i=0;i<30;i++){ memset(K[NK],0,10); strncpy((char*)K[NK],words[i],10); NK++; memset(K[NK],' ',10); strncpy((char*)K[NK],words[i],10); NK++; int L=strlen(words[i]); if(L<10){memset(K[NK],0,10); memcpy(K[NK]+10-L,words[i],L); NK++;} }
  for(long t=820454400;t<946684800;t+=86400){ /* one key per day: time in low 32 bits BE and LE, rest zero */ memset(K[NK],0,10);K[NK][6]=t>>24;K[NK][7]=t>>16;K[NK][8]=t>>8;K[NK][9]=t;NK++; memset(K[NK],0,10);K[NK][0]=t;K[NK][1]=t>>8;K[NK][2]=t>>16;K[NK][3]=t>>24;NK++; }
  // byte-reversed copies of all keys
  int base=NK; for(int i=0;i<base;i++){for(int j=0;j<10;j++)K[NK][j]=K[i][9-j];NK++;}
  fprintf(stderr,"%d keys\n",NK);
  if(control){ // plant: target 7 := bytes 3..20 of the CTR(BE) stream of key#2 at ctr=5
    unsigned char ctr[8]={0},buf[24]; for(int i=0;i<3;i++){uint64_t c=5+i; for(int j=0;j<8;j++)ctr[j]=c>>(56-8*j); enc(ctr,buf+8*i,K[2]);} memcpy(TG[7],buf+3,18); memcpy(&Tlo[7],TG[7],8); NT=8; }
  for(int ki=0;ki<NK;ki++){ const unsigned char*key=K[ki]; unsigned char buf[8*(3+1)];
    // CTR BE and LE: maintain a rolling 3-block window
    for(int e=0;e<2;e++){ unsigned char blk[8]; unsigned char win[32]; int have=0;
      for(long c=0;c<CMAX+2;c++){ for(int j=0;j<8;j++) blk[j]= e? (unsigned char)(c>>(8*j)) : (unsigned char)(c>>(56-8*j)); unsigned char out[8]; enc(blk,out,key);
        memmove(win,win+8,16); memcpy(win+16,out,8); if(have<3)have++; if(have==3) scan(win,24,e?"CTR-LE":"CTR-BE",ki,c-2); } }
    // OFB from IV 0 and IV = E(0) ; stream of CMAX blocks, scan rolling 24 bytes
    for(int iv=0;iv<2;iv++){ unsigned char s[8]={0}; if(iv){enc(s,s,key);} unsigned char win[24]; int have=0;
      for(long c=0;c<CMAX;c++){ enc(s,s,key); memmove(win,win+8,16); memcpy(win+16,s,8); if(have<3)have++; if(have==3) scan(win,24,iv?"OFB-ivE0":"OFB-iv0",ki,c-2); } }
  }
  printf("done CMAX=%ld keys=%d hits=%ld\n",CMAX,NK,hits); return 0; }
