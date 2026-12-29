// Round 5 item 8: Numerical Recipes (2nd ed.) ran0, ran1, ran2, ran3 seeded with idum = -t (and +t for ran0) for t over 1996-2000,
// 20 bytes as floor(256*r), and as the high byte of the integer state (ran0/ran1: iy>>23 of 31-bit). Five orientations, 18-byte match. Planted control.
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#define IA 16807
#define IM 2147483647
#define AM (1.0/IM)
#define IQ 127773
#define IR 2836
#define NTAB 32
#define NDIV (1+(IM-1)/NTAB)
#define EPS 1.2e-7
#define RNMX (1.0-EPS)
static float ran0(long *idum){long k;float ans;*idum^=0x123456789L&0x7fffffff;k=(*idum)/IQ;*idum=IA*(*idum-k*IQ)-IR*k;if(*idum<0)*idum+=IM;ans=AM*(*idum);*idum^=0x123456789L&0x7fffffff;return ans;}
static float ran1(long *idum){int j;long k;static long iy=0;static long iv[NTAB];float temp;
 if(*idum<=0||!iy){if(-(*idum)<1)*idum=1;else *idum=-(*idum);for(j=NTAB+7;j>=0;j--){k=(*idum)/IQ;*idum=IA*(*idum-k*IQ)-IR*k;if(*idum<0)*idum+=IM;if(j<NTAB)iv[j]=*idum;}iy=iv[0];}
 k=(*idum)/IQ;*idum=IA*(*idum-k*IQ)-IR*k;if(*idum<0)*idum+=IM;j=iy/NDIV;iy=iv[j];iv[j]=*idum;if((temp=AM*iy)>RNMX)return RNMX;else return temp;}
#define IM1 2147483563
#define IM2 2147483399
#define AM1 (1.0/IM1)
#define IMM1 (IM1-1)
#define IA1 40014
#define IA2 40692
#define IQ1 53668
#define IQ2 52774
#define IR1 12211
#define IR2 3791
#define NDIV2 (1+IMM1/NTAB)
static float ran2(long *idum){int j;long k;static long idum2=123456789;static long iy=0;static long iv[NTAB];float temp;
 if(*idum<=0){if(-(*idum)<1)*idum=1;else *idum=-(*idum);idum2=(*idum);for(j=NTAB+7;j>=0;j--){k=(*idum)/IQ1;*idum=IA1*(*idum-k*IQ1)-k*IR1;if(*idum<0)*idum+=IM1;if(j<NTAB)iv[j]=*idum;}iy=iv[0];}
 k=(*idum)/IQ1;*idum=IA1*(*idum-k*IQ1)-k*IR1;if(*idum<0)*idum+=IM1;k=idum2/IQ2;idum2=IA2*(idum2-k*IQ2)-k*IR2;if(idum2<0)idum2+=IM2;j=iy/NDIV2;iy=iv[j]-idum2;iv[j]=*idum;if(iy<1)iy+=IMM1;if((temp=AM1*iy)>RNMX)return RNMX;else return temp;}
#define MBIG 1000000000
#define MSEED 161803398
#define MZ 0
#define FAC (1.0/MBIG)
static float ran3(long *idum){static int inext,inextp;static long ma[56];static int iff=0;long mj,mk;int i,ii,k;
 if(*idum<0||iff==0){iff=1;mj=labs(MSEED-labs(*idum));mj%=MBIG;ma[55]=mj;mk=1;for(i=1;i<=54;i++){ii=(21*i)%55;ma[ii]=mk;mk=mj-mk;if(mk<MZ)mk+=MBIG;mj=ma[ii];}
  for(k=1;k<=4;k++)for(i=1;i<=55;i++){ma[i]-=ma[1+(i+30)%55];if(ma[i]<MZ)ma[i]+=MBIG;}inext=0;inextp=31;*idum=1;}
 if(++inext==56)inext=1;if(++inextp==56)inextp=1;mj=ma[inext]-ma[inextp];if(mj<MZ)mj+=MBIG;ma[inext]=mj;return mj*FAC;}
static const uint8_t S0[20]={0x85,0xe2,0x5b,0xfe,0x5c,0x86,0x22,0x6c,0xdb,0x12,0x01,0x6f,0x75,0x53,0xf9,0xd0,0xe6,0x93,0xa2,0x68};
static uint8_t V[5][20]; static uint8_t CTRL[20];
static void chk(const uint8_t*b,const char*gen,long t,const char*how){ if(!memcmp(b,CTRL,20))printf("CONTROL %s t=%ld %s\n",gen,t,how); for(int o=0;o<5;o++)if(!memcmp(b,V[o],18))printf("HIT %s t=%ld %s orient=%d\n",gen,t,how,o);}
static void reset1(){long d=-1; /* force reinit via idum<=0 on next call */ (void)d;}
int main(int argc,char**argv){
  memcpy(V[0],S0,20); for(int i=0;i<20;i++){V[1][i]=S0[19-i];uint8_t b=S0[19-i],r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);V[2][i]=r;b=S0[i];r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);V[3][i]=r;V[4][i]=(S0[i]<<4)|(S0[i]>>4);}
  long t0=atol(argv[1]),t1=atol(argv[2]);
  { long id=-(883612800L+1234); for(int i=0;i<20;i++)CTRL[i]=(uint8_t)(256*ran1(&id)); } // control: ran1, t=883612800+1234, float bytes
  for(long t=t0;t<t1;t++){ uint8_t fb[20],hb[20]; long id;
    id=t; for(int i=0;i<20;i++){float r=ran0(&id); fb[i]=(uint8_t)(256*r); hb[i]=(uint8_t)((id^(0x123456789L&0x7fffffff))>>23);} chk(fb,"ran0",t,"float"); chk(hb,"ran0",t,"hi8");
    id=-t; for(int i=0;i<20;i++){float r=ran1(&id); fb[i]=(uint8_t)(256*r);} chk(fb,"ran1",t,"float");
    id=-t; for(int i=0;i<20;i++){float r=ran2(&id); fb[i]=(uint8_t)(256*r);} chk(fb,"ran2",t,"float");
    id=-t; for(int i=0;i<20;i++){float r=ran3(&id); fb[i]=(uint8_t)(256*r);} chk(fb,"ran3",t,"float");
  }
  printf("done %ld..%ld\n",t0,t1); return 0; }
