// Single-prefix invariant-cylinder search under the alternating drive B = G_1 o G_0.
// For the orbit of a seed (bitstring, char k -> position k+1, drive 01 from t=0), at transient times t=0,2,4,...,tmax
// and widths N=1..Nmax, test whether the width-N prefix u at time t satisfies B^m([u]) subseteq [u]: every one of the
// 2^(2m) values of cells N+1..N+2m returns the same first N cells after 2m steps (return lemma: no other cell can
// influence positions <= N within 2m steps). Reports the first (t, N) found.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define MAXW 64
static void step(uint64_t *r, uint64_t *n, int nw, int cnext){
    uint64_t carry=0;
    for(int k=0;k<nw;k++){ uint64_t w=r[k]; uint64_t left=(w<<1)|carry; uint64_t right=(w>>1)|((k+1<nw)?(r[k+1]<<63):0);
        n[k]=left^(w|right); carry=w>>63; }
    n[0]=(n[0]&~1ULL)|(uint64_t)cnext;
}
static inline void setbit(uint64_t *r,long i,int v){ if(v) r[i>>6]|=1ULL<<(i&63); else r[i>>6]&=~(1ULL<<(i&63)); }
static inline int getbit(const uint64_t *r,long i){ return (r[i>>6]>>(i&63))&1; }
int main(int argc,char**argv){
    if(argc<5){fprintf(stderr,"usage: cylcheck seedbits m Nmax tmax\n");return 1;}
    const char*bits=argv[1]; int m=atoi(argv[2]); int Nmax=atoi(argv[3]); int tmax=atoi(argv[4]);
    int W=strlen(bits); long ncells=tmax+W+Nmax+4*m+200; int nw=(ncells+63)/64+1;
    uint64_t *row=calloc(nw,8),*nxt=calloc(nw,8),*a=calloc(nw,8),*b=calloc(nw,8);
    for(int i=0;i<W;i++) setbit(row,i+1,bits[i]=='1');
    for(int t=0;t<=tmax;t++){
        if(t%2==0){
            for(int N=1;N<=Nmax;N++){
                int ok=1;
                for(long ext=0; ext<(1L<<(2*m)) && ok; ext++){
                    memset(a,0,nw*8);
                    for(int i=1;i<=N;i++) setbit(a,i,getbit(row,i));
                    for(int i=0;i<2*m;i++) setbit(a,N+1+i,(ext>>i)&1);
                    int act=(N+2*m+2)/64+2; if(act>nw) act=nw;
                    for(int s=0;s<2*m;s++){ step(a,b,act,(s+1)&1); uint64_t*tmp=a;a=b;b=tmp; }
                    for(int i=1;i<=N;i++) if(getbit(a,i)!=getbit(row,i)){ ok=0; break; }
                }
                if(ok){ printf("seed=%s m=%d: at time %d the width-%d prefix is B^%d-invariant for every continuation: ",bits,m,t,N,m);
                        for(int i=1;i<=N;i++) putchar('0'+getbit(row,i)); printf("\n"); return 0; }
            }
        }
        int act=(t+W+4)/64+2; if(act>nw) act=nw;
        step(row,nxt,act,(t+1)&1); uint64_t*tmp=row;row=nxt;nxt=tmp;
    }
    printf("seed=%s m=%d: no B^%d-invariant single prefix of width <= %d at any even time <= %d\n",bits,m,m,Nmax,tmax);
    return 0;
}
