// Round 5 item 10: SSLeay/OpenSSL 0.9.2b md_rand.c default seeding, reproduced from the source (crypto/rand/md_rand.c, tag OpenSSL_0_9_2b):
//   RAND_seed(&m,sizeof m) [uninitialised MD_CTX on the stack], RAND_seed(pid), RAND_seed(uid), RAND_seed(time), [/dev/urandom if present], then RAND_bytes(20).
// The stack contents and the caller's uninitialised output buffer enter the pool, so the model below ASSUMES both are zero (and no /dev/urandom);
// a negative result closes only that assumption. 32-bit little-endian layout (x86): MD5_CTX 92 bytes, long 4 bytes, md_count long[2]. MD5 (default) and SHA-1 builds.
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <openssl/md5.h>
#include <openssl/sha.h>
#define STATE_SIZE 1023
static int USE_SHA=0, BE=0; static int DL;
typedef struct { MD5_CTX m5; SHA_CTX s1; } CTX;
static void H_init(CTX*c){ if(USE_SHA)SHA1_Init(&c->s1); else MD5_Init(&c->m5);}
static void H_upd(CTX*c,const void*p,size_t n){ if(USE_SHA)SHA1_Update(&c->s1,p,n); else MD5_Update(&c->m5,p,n);}
static void H_fin(unsigned char*o,CTX*c){ if(USE_SHA)SHA1_Final(o,&c->s1); else MD5_Final(o,&c->m5);}
typedef struct { int state_num,state_index; unsigned char state[STATE_SIZE+20]; unsigned char md[20]; uint32_t md_count[2]; } POOL;
static void rseed(POOL*P,const unsigned char*buf,int num){ int i,j,k,st_idx=P->state_index,st_num=P->state_num; CTX m;
  P->state_index+=num; if(P->state_index>=STATE_SIZE){P->state_index%=STATE_SIZE;P->state_num=STATE_SIZE;} else if(P->state_num<STATE_SIZE){ if(P->state_index>P->state_num)P->state_num=P->state_index; }
  for(i=0;i<num;i+=DL){ j=num-i; j=(j>DL)?DL:j; H_init(&m); H_upd(&m,P->md,DL); k=(st_idx+j)-STATE_SIZE;
    if(k>0){H_upd(&m,&P->state[st_idx],j-k);H_upd(&m,&P->state[0],k);} else H_upd(&m,&P->state[st_idx],j);
    H_upd(&m,buf,j); unsigned char mc[8]; if(BE){for(int q=0;q<4;q++){mc[q]=P->md_count[0]>>(24-8*q);mc[4+q]=P->md_count[1]>>(24-8*q);}} else {memcpy(mc,&P->md_count[0],4);memcpy(mc+4,&P->md_count[1],4);} H_upd(&m,mc,8); H_fin(P->md,&m); P->md_count[1]++; buf+=j;
    for(k=0;k<j;k++){P->state[st_idx++]^=P->md[k]; if(st_idx>=STATE_SIZE){st_idx=0;st_num=STATE_SIZE;}} } }
static void rbytes(POOL*P,unsigned char*buf,int num){ int i,j,k,st_num,st_idx; CTX m; st_idx=P->state_index; st_num=P->state_num; P->state_index+=num; if(P->state_index>P->state_num)P->state_index%=P->state_num;
  while(num>0){ j=(num>=DL/2)?DL/2:num; num-=j; H_init(&m); H_upd(&m,&P->md[DL/2],DL/2); unsigned char mc[8]; if(BE){for(int q=0;q<4;q++){mc[q]=P->md_count[0]>>(24-8*q);mc[4+q]=P->md_count[1]>>(24-8*q);}} else {memcpy(mc,&P->md_count[0],4);memcpy(mc+4,&P->md_count[1],4);} H_upd(&m,mc,8); H_upd(&m,buf,j);
    k=(st_idx+j)-st_num; if(k>0){H_upd(&m,&P->state[st_idx],j-k);H_upd(&m,&P->state[0],k);} else H_upd(&m,&P->state[st_idx],j); H_fin(P->md,&m);
    for(i=0;i<j;i++){ if(st_idx>=st_num)st_idx=0; P->state[st_idx++]^=P->md[i]; *(buf++)=P->md[i+DL/2]; } }
  H_init(&m); unsigned char mc[8]; if(BE){for(int q=0;q<4;q++){mc[q]=P->md_count[0]>>(24-8*q);mc[4+q]=P->md_count[1]>>(24-8*q);}} else {memcpy(mc,&P->md_count[0],4);memcpy(mc+4,&P->md_count[1],4);} H_upd(&m,mc,8); P->md_count[0]++; H_upd(&m,P->md,DL); H_fin(P->md,&m); }
static const uint8_t S0[20]={0x85,0xe2,0x5b,0xfe,0x5c,0x86,0x22,0x6c,0xdb,0x12,0x01,0x6f,0x75,0x53,0xf9,0xd0,0xe6,0x93,0xa2,0x68};
static uint8_t V[5][20];
static void put4(unsigned char*b,uint32_t v){ if(BE){b[0]=v>>24;b[1]=v>>16;b[2]=v>>8;b[3]=v;} else {b[0]=v;b[1]=v>>8;b[2]=v>>16;b[3]=v>>24;} }
int main(int argc,char**argv){
  memcpy(V[0],S0,20); for(int i=0;i<20;i++){V[1][i]=S0[19-i];uint8_t b=S0[19-i],r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);V[2][i]=r;b=S0[i];r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);V[3][i]=r;V[4][i]=(S0[i]<<4)|(S0[i]>>4);}
  long t0=atol(argv[1]),t1=atol(argv[2]); int pidmax=atoi(argv[3]); const uint32_t UIDS[]={0,500,1000,100}; int control=(argc>4);
  unsigned char zeros[96]={0}; long n=0;
  for(int sha=0;sha<2;sha++)for(int be=0;be<2;be++){ USE_SHA=sha; BE=be; DL=sha?20:16; int ctxsz=sha?96:92;
   for(long t=t0;t<t1;t++)for(int pid=1;pid<=pidmax;pid++)for(int u=0;u<4;u++){ POOL P; memset(&P,0,sizeof P); unsigned char l[4],out[20]={0};
     rseed(&P,zeros,ctxsz); put4(l,pid); rseed(&P,l,4); put4(l,UIDS[u]); rseed(&P,l,4); put4(l,(uint32_t)t); rseed(&P,l,4); rbytes(&P,out,20); n++;
     if(control&&t==t0&&pid==7&&u==1&&sha==0&&be==0){printf("CONTROL-OUTPUT md5 le t=%ld pid=7 uid=500: ",t);for(int i=0;i<20;i++)printf("%02x",out[i]);printf("\n");}
     for(int o=0;o<5;o++)if(!memcmp(out,V[o],18))printf("HIT sha=%d be=%d t=%ld pid=%d uid=%u o=%d\n",sha,be,t,pid,UIDS[u],o); } }
  printf("done %ld..%ld pid<=%d (%ld pools)\n",t0,t1,pidmax,n); return 0; }
