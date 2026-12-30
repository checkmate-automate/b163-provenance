/* Focused no-counter phrase sweep for the B-163 seed. Hashes: SHA-1, SHA-0, RIPEMD-160.
   Targets: seed, byte-reversed seed, bit-reversed seed.
   Part A: "Jerry deserves a raise" template family x case x trailing variants.
   Part B: five-word sentence grammar [Subj][Verb][Det][Adj][Noun] x case x trailing variants (SHA-1, SHA-0).
   Part C: all ordered 5-tuples from a 64-word list, lower-case, single spaces, SHA-1 only. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <openssl/sha.h>
#include <openssl/ripemd.h>
#include "sha0.h"
static unsigned char TG[3][20]; static uint64_t tg8[3]; static long nh=0;
static void mk(void){ const unsigned char T[20]={0x85,0xe2,0x5b,0xfe,0x5c,0x86,0x22,0x6c,0xdb,0x12,0x01,0x6f,0x75,0x53,0xf9,0xd0,0xe6,0x93,0xa2,0x68};
 memcpy(TG[0],T,20); for(int i=0;i<20;i++)TG[1][i]=T[19-i]; for(int i=0;i<20;i++){unsigned char b=T[19-i],r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);TG[2][i]=r;} for(int t=0;t<3;t++)memcpy(&tg8[t],TG[t],8);}
static inline void chk(const unsigned char*h,const char*alg,const char*s){ uint64_t x;memcpy(&x,h,8); for(int i=0;i<3;i++) if(x==tg8[i]&&!memcmp(h,TG[i],20)){printf("HIT target%d %s \"%s\"\n",i,alg,s);fflush(stdout);} }
static void try3(const char*s,int full){ unsigned char h[20]; size_t L=strlen(s); SHA1((const unsigned char*)s,L,h); chk(h,"sha1",s); nh++;
 if(full){ sha0((const unsigned char*)s,L,h); chk(h,"sha0",s); RIPEMD160((const unsigned char*)s,L,h); chk(h,"ripemd160",s); nh+=2; } }
static void variantsB(const char*base){ char b[256],c[256]; for(int t=0;t<2;t++){ snprintf(b,sizeof b,"%s%s",base,t?".":""); unsigned char h[20]; size_t L=strlen(b); SHA1((unsigned char*)b,L,h);chk(h,"sha1",b); sha0((unsigned char*)b,L,h);chk(h,"sha0",b); for(size_t i=0;i<=L;i++)c[i]=(b[i]>='A'&&b[i]<='Z')?b[i]+32:b[i]; SHA1((unsigned char*)c,L,h);chk(h,"sha1",c); sha0((unsigned char*)c,L,h);chk(h,"sha0",c); nh+=4; } }
static void variants(const char*base,int full){ static const char*tail[]={"","."," ","!","\n",".\n"}; char b[256],c[256];
 for(int t=0;t<6;t++){ snprintf(b,sizeof b,"%s%s",base,tail[t]);
  try3(b,full); size_t L=strlen(b);
  for(size_t i=0;i<=L;i++)c[i]=(b[i]>='A'&&b[i]<='Z')?b[i]+32:b[i]; try3(c,full);
  for(size_t i=0;i<=L;i++)c[i]=(b[i]>='a'&&b[i]<='z')?b[i]-32:b[i]; try3(c,full);
  if(t==0){ size_t j=0; for(size_t i=0;i<=L;i++) if(b[i]!=' ')c[j++]=b[i]; try3(c,full); } } }
static const char*subj[]={"Jerry","Jerry Solinas","Solinas","Jerome Solinas","Jerome","Jerry A. Solinas","Jerry A Solinas","J. Solinas","J Solinas","JAS","NSA","The NSA","I","We","Everyone","Nobody","Someone","My boss","The boss","R21","R2","Mike","Mike Reiter","Reiter","Dan","Don","Don Johnson","Scott","Alfred","Neal","Koblitz","Miller","Victor Miller","Certicom","NIST","The government","Fort Meade","Maryland","Baltimore","Ravens","Orioles"};
static const char*verb[]={"deserves","needs","wants","should get","gets","merits","has earned","earned","requires","demands","should have","will get","got","likes","loves","hates","would like","must have","ought to get","is owed","asked for","wrote","generated","chose","picked","hashed","made","found","computed","selected","is","was","am","are","has","had","want","need","deserve","like"};
static const char*det[]={"a","the","another","his","my","this","that","no","some","every","one","two","three","five","big","a big","a large","a huge","a small","a decent","a fat","a good","a nice","a new","an","our","their","your"};
static const char*adj[]={"","big","large","huge","small","decent","fat","good","nice","new","old","random","secure","strong","weak","binary","prime","anomalous","elliptic","verifiable","verifiably random","Koblitz","pseudorandom","real","true","fair","modest","substantial","significant","well deserved","long overdue","overdue","immediate","generous","little","tiny","massive","hefty","federal","annual"};
static const char*noun[]={"raise","pay raise","pay rise","rise","promotion","bonus","vacation","day off","medal","new car","coffee","beer","break","cookie","donut","seed","curve","curves","key","number","hash","field","point","polynomial","basis","normal basis","example","test","parameter","parameters","secret","phrase","sentence","password","standard","algorithm","signature","lunch","pizza","holiday","week off","week","month","year","salary","cheque","check","car","house","boat","dog","cat","life","job","office","desk","computer","workstation","Sun","sparc","pager","nap","drink","sandwich","bagel","candy","sticker","raise now","raise today","trophy","award","prize","hug","thank you","gold star","vacation day","sabbatical","retirement","pension","bike","plane","ticket","bigger office","window","parking spot","corner office","better title","fancy title","hat","sweater","jacket","tie","umbrella","pen","mug","pin","plaque","medal of honor","cigar","steak","burrito","taco","fish","crab","crabs","crab cake","crab cakes","oyster","oysters","shrimp","lobster","chili","soup","salad","breakfast","dinner","supper","snack","nap now","sleep","rest","weekend","long weekend","secret phrase","random seed","random number","one six three","163","sect163r2","B-163","K-163","elliptic curve"};
#define N(a) (int)(sizeof(a)/sizeof(a[0]))
int main(int argc,char**argv){ mk(); char s[256];
 /* Part A: exact anecdote family, full hash set */
 const char*A1[]={"Jerry","Jerry Solinas","Solinas","Jerome Solinas","Give Jerry","Give Jerry Solinas","Jerry A. Solinas","Jerry A Solinas","J. Solinas","J A Solinas","Jerome A. Solinas","Jerome A Solinas"};
 const char*A2[]={"deserves","needs","wants","should get","gets","merits","has earned","earned","requires","demands",""};
 const char*A3[]={"a","the","another","his","a big","a large","a huge","a small","a decent","a fat","a good","a nice","an immediate","a substantial","a well deserved","a long overdue",""};
 const char*A4[]={"raise","pay raise","pay rise","rise","promotion","bonus","vacation","day off","medal","new car","coffee","beer","break","cookie","donut","raise now","raise today","salary increase","increase","higher salary","more money","money"};
 for(int a=0;a<N(A1);a++)for(int b=0;b<N(A2);b++)for(int c=0;c<N(A3);c++)for(int d=0;d<N(A4);d++){
  int n=snprintf(s,sizeof s,"%s",A1[a]); if(A2[b][0])n+=snprintf(s+n,sizeof s-n," %s",A2[b]); if(A3[c][0])n+=snprintf(s+n,sizeof s-n," %s",A3[c]); snprintf(s+n,sizeof s-n," %s",A4[d]); variants(s,1); }
 long nA=nh; fprintf(stderr,"part A done: %ld hashes\n",nA);
 /* Part B: grammar, SHA-1+SHA-0 (no RIPEMD) via full=1 is 3 hashes; keep full=1 for breadth */
 for(int a=0;a<30;a++)for(int b=0;b<30;b++)for(int c=0;c<12;c++)for(int d=0;d<20;d++)for(int e=0;e<80;e++){
  int n=snprintf(s,sizeof s,"%s %s %s",subj[a],verb[b],det[c]); if(adj[d][0])n+=snprintf(s+n,sizeof s-n," %s",adj[d]); snprintf(s+n,sizeof s-n," %s",noun[e]); variantsB(s); }
 fprintf(stderr,"part B done: %ld hashes\n",nh-nA); long nB=nh;
 /* Part C: 64-word list, all ordered 5-tuples, lowercase, SHA-1 only */
 const char*W[64]={"the","of","and","to","a","in","is","it","you","that","he","was","for","on","are","with","as","i","his","they","be","at","one","have","this","from","or","had","by","not","but","what","all","were","we","when","your","can","said","there","use","an","each","which","she","do","how","their","if","will","up","other","about","out","many","then","them","these","so","some","her","would","make","like"};
 if(argc>1){ unsigned char h[20];
 for(int a=0;a<64;a++){ for(int b=0;b<64;b++)for(int c=0;c<64;c++)for(int d=0;d<64;d++)for(int e=0;e<64;e++){ int L=snprintf(s,sizeof s,"%s %s %s %s %s",W[a],W[b],W[c],W[d],W[e]); SHA1((unsigned char*)s,L,h); chk(h,"sha1",s);} nh+=64L*64*64*64; fprintf(stderr,"C: %d/64\r",a+1);} fprintf(stderr,"\npart C done: %ld hashes\n",nh-nB); }
 printf("total hashes: %ld\n",nh); return 0; }
