// Driven right half-line cone for Rule 30: x_i(t+1)=x_{i-1}(t) ^ (x_i(t)|x_{i+1}(t)), i>=1, x_0(t)=drive[t mod p].
// Seed y occupies positions 1..W at t=0 (bit i-1 of y -> x_i(0)).
// Records h(t)=x_1(t) at times with drive bit 0, as a packed bit array, then tests eventual periodicity.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static uint64_t *row, *nxt;
static int nwords;

static inline int getbit(const uint64_t *r, long i){ return (r[i>>6]>>(i&63))&1; }
static inline void setbit(uint64_t *r, long i, int v){ if(v) r[i>>6]|=1ULL<<(i&63); else r[i>>6]&=~(1ULL<<(i&63)); }

// one step over words 0..nw-1 (cells 0..64*nw-1); cell 0 is then overwritten by the drive
static void step(uint64_t *r, uint64_t *n, int nw, int cnext){
    uint64_t carry_left = 0; // bit 63 of previous word -> bit 0 of shifted-left
    for(int k=0;k<nw;k++){
        uint64_t w = r[k];
        uint64_t left = (w<<1) | carry_left;             // x_{i-1}
        uint64_t right = (w>>1) | ((k+1<nw)? (r[k+1]<<63):0); // x_{i+1}
        n[k] = left ^ (w | right);
        carry_left = w>>63;
    }
    n[0] = (n[0] & ~1ULL) | (uint64_t)cnext;
}

// returns minimal p<=pmax with tail>=tailmin, sets *onset; else 0
static long find_period(const uint8_t *h, long L, long pmax, long tailmin, long *onset){
    for(long p=1;p<=pmax;p++){
        long n=L-1-p;
        while(n>=0 && h[n]==h[n+p]) n--;
        long tail = L-1-p-n;   // number of matched positions
        if(tail>=tailmin){ *onset=n+1; return p; }
    }
    return 0;
}

int main(int argc, char **argv){
    if(argc<6){ fprintf(stderr,"usage: cone W T pmax tailmin mode [seed|ystart yend] [drive]\n mode=census: all seeds 0..2^W-1; mode=one: given seed (decimal)\n"); return 1; }
    int W=atoi(argv[1]); long T=atol(argv[2]); long pmax=atol(argv[3]); long tailmin=atol(argv[4]);
    const char *mode=argv[5];
    const char *drive = (argc>7)? argv[7] : "01";
    int p=strlen(drive);
    long ncells = T + W + 70;
    nwords = (ncells+63)/64 + 1;
    row = calloc(nwords, 8); nxt = calloc(nwords, 8);
    long Lh = T; uint8_t *h = malloc(Lh);
    unsigned long long ystart=0, yend=(1ULL<<W);
    const char *bits=NULL;
    if(!strcmp(mode,"one")){ ystart=strtoull(argv[6],0,10); yend=ystart+1; }
    else if(!strcmp(mode,"bits")){ bits=argv[6]; W=strlen(bits); ystart=0; yend=1; ncells = T + W + 70; nwords=(ncells+63)/64+1; row=realloc(row,nwords*8); nxt=realloc(nxt,nwords*8); }
    else if(argc>6 && strcmp(mode,"census")==0){ /* optional range */ }
    long captured=0, total=0;
    for(unsigned long long y=ystart;y<yend;y++){
        memset(row,0,nwords*8);
        if(bits){ for(int i=0;i<W;i++) setbit(row,i+1,bits[i]=='1'); } else { for(int i=0;i<W;i++) setbit(row,i+1,(y>>i)&1); }
        setbit(row,0,drive[0]-'0');
        long lh=0;
        int active = 2; // number of words in use (grows by one every 64 steps)
        for(long t=0;t<T;t++){
            int c = drive[t%p]-'0';
            if(c==0) h[lh++] = getbit(row,1);
            if((t+W+4)/64+2 > active) active = (t+W+4)/64+2;
            if(active>nwords) active=nwords;
            step(row,nxt,active,drive[(t+1)%p]-'0');
            uint64_t *tmp=row; row=nxt; nxt=tmp;
        }
        long onset=-1; long per=find_period(h,lh,pmax,tailmin,&onset);
        long ones=0; for(long i=0;i<lh;i++) ones+=h[i];
        total++; if(per) captured++;
        if(!strcmp(mode,"one") || !strcmp(mode,"bits") || per || W<=8){
            printf("seed=%llu W=%d drive=%s T=%ld samples=%ld ones=%ld period=%ld onset=%ld", y, W, drive, T, lh, ones, per, onset);
            if(!strcmp(mode,"one")){ printf(" first200="); for(int i=0;i<200 && i<lh;i++) putchar('0'+h[i]); }
            printf("\n");
        }
    }
    fprintf(stderr,"W=%d T=%ld pmax=%ld tailmin=%ld drive=%s total=%ld captured=%ld uncaptured=%ld\n",W,T,pmax,tailmin,drive,total,captured,total-captured);
    return 0;
}
