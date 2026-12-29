// Round 5 item 9: Python 1.5.2 whrandom (Wichmann-Hill). Time seeding reduces the state to (x,y,z) each in 0..255 (zero -> 1):
//   t = long(time.time()*256); t = int((t&0xffffff) ^ (t>>24)); x,y,z = successive low bytes of t. So all time-seeded states are the 2^24 triples.
// Bytes: int(random()*256) and randint(0,255) = int(random()*256) (same), and int(random()*255). Also the double-precision rounding as in Python (x/30269.0 + ...) % 1.0.
// Five orientations, 18-byte match. Planted control.
#include <stdio.h>
#include <stdint.h>
#include <string.h>
static const uint8_t S0[20]={0x85,0xe2,0x5b,0xfe,0x5c,0x86,0x22,0x6c,0xdb,0x12,0x01,0x6f,0x75,0x53,0xf9,0xd0,0xe6,0x93,0xa2,0x68};
static uint8_t V[5][20],CTRL[20];
static void gen(int x,int y,int z,uint8_t*b256,uint8_t*b255){for(int i=0;i<20;i++){x=(171*x)%30269;y=(172*y)%30307;z=(170*z)%30323;double r=x/30269.0+y/30307.0+z/30323.0;r=r-(long)r;b256[i]=(uint8_t)(int)(r*256);b255[i]=(uint8_t)(int)(r*255);}}
int main(){
  memcpy(V[0],S0,20); for(int i=0;i<20;i++){V[1][i]=S0[19-i];uint8_t b=S0[19-i],r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);V[2][i]=r;b=S0[i];r=0;for(int j=0;j<8;j++)r|=((b>>j)&1)<<(7-j);V[3][i]=r;V[4][i]=(S0[i]<<4)|(S0[i]>>4);}
  uint8_t d[20]; gen(17,200,99,CTRL,d);
  uint8_t a[20],c[20];
  for(int x=1;x<256;x++)for(int y=1;y<256;y++)for(int z=1;z<256;z++){ gen(x,y,z,a,c);
    if(!memcmp(a,CTRL,20))printf("CONTROL %d %d %d\n",x,y,z);
    for(int o=0;o<5;o++){if(!memcmp(a,V[o],18))printf("HIT 256 %d %d %d o=%d\n",x,y,z,o);if(!memcmp(c,V[o],18))printf("HIT 255 %d %d %d o=%d\n",x,y,z,o);}}
  printf("done 2^24 states\n"); return 0; }
