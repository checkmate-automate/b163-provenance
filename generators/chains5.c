// SHA-1 iteration chains, increments and SHA-1(x+k) from each corpus value, k up to N, against the B-163 seed and reversals.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <openssl/sha.h>
static unsigned char TG[5][20]; static int SKIP[5]={18,0,0,18,18};
static void hexin(const char*h,unsigned char*b,int n){for(int i=0;i<n;i++){unsigned v;sscanf(h+2*i,"%2x",&v);b[i]=v;}}
static int match(const unsigned char*h){for(int t=0;t<5;t++){int ok=1;for(int i=0;i<20;i++){if(i>=SKIP[t]&&i<SKIP[t]+2)continue;if(h[i]!=TG[t][i]){ok=0;break;}} if(ok)return t;} return -1;}
static void add1(unsigned char*b,int n){for(int i=n-1;i>=0;i--){if(++b[i])break;}}
int main(int argc,char**argv){ long N=atol(argv[1]);
 hexin("85e25bfe5c86226cdb12016f7553f9d0e693a268",TG[0],20); for(int i=0;i<20;i++)TG[1][i]=TG[0][19-i];
 for(int i=0;i<20;i++){unsigned char x=TG[0][19-i],r=0;for(int j=0;j<8;j++)r|=((x>>j)&1)<<(7-j);TG[2][i]=r;}
 for(int i=0;i<20;i++){unsigned char x=TG[0][i],r=0;for(int j=0;j<8;j++)r|=((x>>j)&1)<<(7-j);TG[3][i]=r;}
 for(int i=0;i<20;i++){unsigned char x=TG[0][i];TG[4][i]=(x<<4)|(x>>4);}
 char line[1024]; int n=0;
 while(fgets(line,sizeof line,stdin)){ char name[256],hex[520]; if(sscanf(line,"%255s %519s",name,hex)!=2)continue; int L=strlen(hex)/2; unsigned char x[260],h[20]; hexin(hex,x,L); n++;
  memcpy(h,x,20<L?20:L); unsigned char cur[260]; memcpy(cur,x,L); int cl=L;
  for(long k=1;k<=N;k++){ SHA1(cur,cl,h); int m=match(h); if(m>=0)printf("HIT sha1^%ld(%s) -> target%d\n",k,name,m); memcpy(cur,h,20); cl=20; }
  if(L==20){ unsigned char y[20]; memcpy(y,x,20); for(long k=0;k<=N;k++){ int m=match(y); if(m>=0&&k)printf("HIT %s+%ld -> target%d\n",name,k,m); SHA1(y,20,h); m=match(h); if(m>=0)printf("HIT sha1(%s+%ld) -> target%d\n",name,k,m); add1(y,20);} }
 }
 printf("done %d values N=%ld\n",n,N); return 0; }
