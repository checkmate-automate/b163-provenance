/* nistgen.c -- reconstruction of the generator that produced the NIST P- and B-curve seeds.
 *
 * Reconstructed pipeline (recovered from the published seeds, 1997-1998 sessions):
 *   prime curves : srand48(time(NULL));  seed byte i = lrand48() >> 23;  20 bytes per candidate
 *   binary curves: srand48(time(NULL)/2); seed word i = lrand48();       5 x 31-bit words per candidate,
 *                  each stored as a 32-bit big-endian word (so bit 31 of every word is 0)
 * Candidate k uses outputs 20(k-1)+1 .. 20k (prime) or 5(k-1)+1 .. 5k (binary).
 * The accepted curve is the first candidate (after any hidden filtering) whose expansion gives a usable curve.
 *
 *   ./nistgen                     reproduce the nine known seeds from their clock values
 *   ./nistgen scan LO HI DEPTH    try every clock value in [LO,HI), both pipelines, DEPTH candidates; report any
 *                                 candidate equal to the B-163 seed (or any of the ten NIST seeds)
 * No libc dependence on drand48: the LCG is written out so the result is identical on any platform.
 */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>

#define A 0x5DEECE66DULL
#define C 0xBULL
#define M48 ((1ULL<<48)-1)

typedef struct { uint64_t x; } lcg;
static void srand48_(lcg *g, uint32_t t){ g->x = ((uint64_t)t<<16) | 0x330E; }
static uint32_t lrand48_(lcg *g){ g->x = (A*g->x + C) & M48; return (uint32_t)(g->x>>17); }

static void prime_candidate(lcg *g, uint8_t s[20]){ for(int i=0;i<20;i++) s[i]=(uint8_t)(lrand48_(g)>>23); }
static void binary_candidate(lcg *g, uint8_t s[20]){
    uint32_t w[5]; for(int i=0;i<5;i++) w[i]=lrand48_(g);
    /* five 32-bit big-endian words, each holding one 31-bit lrand48() value (top bit of every word is 0) */
    for(int i=0;i<5;i++){ s[4*i]=w[i]>>24; s[4*i+1]=w[i]>>16; s[4*i+2]=w[i]>>8; s[4*i+3]=w[i]; }
}

static const struct { const char *name; const char *seed; uint32_t clock; int binary; int cand; } KNOWN[] = {
 {"P-192","3045ae6fc8422f64ed579528d38120eae12196d5",863966734,0,139},
 {"P-224","bd71344799d5c7fcdc45b59fa3b9ab8f6a948bc5",891607927,0,7026},
 {"P-256","c49d360886e704936a6678e1139d26b7819f7e90",871696354,0,1842},
 {"P-384","a335926aa319a27a1d00896a6773a4827acdac73",872952608,0,2688},
 {"P-521","d09e8800291cb85396cc6717393284aaa0da64ba",871002724,0,1136},
 {"B-233","74d59ff07f6b413d0ea14b344b20a2db049b50c3",446413329,1,155},   /* clock/2 = 892826658 -> 17 Apr 1998 15:24:18 UTC */
 {"B-283","77e2b07370eb0f832a6dd5b62dfc88cd06bb84be",446413432,1,32},
 {"B-409","4099b5a457f9d69f79213d094c4bcd4d4262210b",446413509,1,60},
 {"B-571","2aa058f73a0e33ab486b0f610410c53a7f132310",446413564,1,73},
 {"B-163","85e25bfe5c86226cdb12016f7553f9d0e693a268",0,1,0},            /* unexplained: no clock value produces it */
};
#define NK (sizeof KNOWN/sizeof KNOWN[0])
static uint8_t TARGET[NK][20];
static void unhex(const char*h,uint8_t*o){ for(int i=0;i<20;i++){ unsigned b; sscanf(h+2*i,"%2x",&b); o[i]=b; } }
static void phex(const uint8_t*s){ for(int i=0;i<20;i++) printf("%02x",s[i]); }

int main(int argc,char**argv){
    for(size_t i=0;i<NK;i++) unhex(KNOWN[i].seed,TARGET[i]);
    if(argc==1){
        for(size_t i=0;i<NK;i++){
            if(!KNOWN[i].clock){ printf("%s  no reconstruction (see scan mode)\n",KNOWN[i].name); continue; }
            lcg g; srand48_(&g,KNOWN[i].clock); uint8_t s[20]; int found=0;
            for(int k=1;k<=KNOWN[i].cand;k++){
                if(KNOWN[i].binary) binary_candidate(&g,s); else prime_candidate(&g,s);
                if(!memcmp(s,TARGET[i],20)){ printf("%s  clock %u  candidate #%d  ",KNOWN[i].name,KNOWN[i].clock,k); phex(s); printf("  %s\n",k==KNOWN[i].cand?"OK":"(unexpected index)"); found=1; break; }
            }
            if(!found) printf("%s  NOT reproduced\n",KNOWN[i].name);
        }
        return 0;
    }
    if(argc==5 && !strcmp(argv[1],"scan")){
        uint32_t lo=strtoul(argv[2],0,10),hi=strtoul(argv[3],0,10); int depth=atoi(argv[4]); long hits=0;
        for(uint32_t t=lo;t<hi;t++) for(int bin=0;bin<2;bin++){
            lcg g; srand48_(&g,t); uint8_t s[20];
            for(int k=1;k<=depth;k++){
                if(bin) binary_candidate(&g,s); else prime_candidate(&g,s);
                for(size_t i=0;i<NK;i++) if(!memcmp(s,TARGET[i],20)){ printf("HIT %s clock %u pipeline %s candidate #%d\n",KNOWN[i].name,t,bin?"binary":"prime",k); hits++; }
            }
        }
        printf("scan %u..%u depth %d: %ld hits\n",lo,hi,depth,hits); return 0;
    }
    fprintf(stderr,"usage: %s | %s scan LO HI DEPTH\n",argv[0],argv[0]); return 1;
}
