/* Exact singleton ECA rows, bit-packed; counts K-bit windows x_t(a..a+K-1)
   for t < T at given sites a, dumping counts at power-of-two checkpoints.
   usage: rows_windows RULE LOG2T OUTPREFIX a1 a2 ...                   */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define K 14
int main(int argc,char**argv){
  if(argc<5){fprintf(stderr,"usage\n");return 2;}
  int rule=atoi(argv[1]); int lg=atoi(argv[2]); const char*pre=argv[3];
  int na=argc-4; long *a=malloc(na*sizeof(long));
  for(int k=0;k<na;k++) a[k]=atol(argv[4+k]);
  long T=1L<<lg, W=T+64; long nb=2*W+1, nw=nb/64+2;
  uint64_t *x=calloc(nw,8),*y=calloc(nw,8);
  uint32_t *cnt=calloc((size_t)na<<K,4);
  #define GET(v,b) ((v[(b)>>6]>>((b)&63))&1ULL)
  x[W>>6]|=1ULL<<(W&63);
  for(long t=0;t<T;t++){
    for(int k=0;k<na;k++){ unsigned w=0;
      for(int j=0;j<K;j++) w|=(unsigned)GET(x,a[k]+j+W)<<j;
      cnt[((size_t)k<<K)+w]++; }
    long t1=t+1;
    if(((t1)&(t1-1))==0 && t1>=(1L<<16)){
      char fn[512]; snprintf(fn,sizeof fn,"%s_T%ld.bin",pre,t1);
      FILE*f=fopen(fn,"wb"); fwrite(cnt,4,(size_t)na<<K,f); fclose(f);}
    long lo=(W-t-2)>>6, hi=(W+t+2)>>6; if(lo<1)lo=1; if(hi>nw-2)hi=nw-2;
    for(long i=lo;i<=hi;i++){
      uint64_t C=x[i], L=(C<<1)|(x[i-1]>>63), R=(C>>1)|(x[i+1]<<63), r=0;
      for(int p=0;p<8;p++) if((rule>>p)&1){
        uint64_t m=((p&4)?L:~L)&((p&2)?C:~C)&((p&1)?R:~R); r|=m; }
      y[i]=r; }
    for(long i=lo;i<=hi;i++){ x[i]=y[i]; }
  }
  return 0;
}
