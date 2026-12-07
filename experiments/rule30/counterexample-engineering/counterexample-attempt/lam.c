// Incremental sideways completion (Lambda) for c=(01)^inf, l=(e0,1,e1,1,...).
// a_0(t)=t%2; a_1(2k)=e_k, a_1(2k+1)=1; a_{m+1}(t)=a_m(t+1)^(a_m(t)|a_{m-1}(t)).
// After K letters, a_m(t) is known for t <= 2K-m (m>=1), so y(-m)=a_m(0) for m<=2K.
// Digit d_j = y(-(2j+1)) | y(-(2j+2))<<1, determined by e_0..e_j.
// Modes:
//   fixed <efile>          : read e (chars '0'/'1'), print d_j per line "j e_j odd even"
//   greedy <J> <policy>    : policy 0 = myopic (prefer d_j=0, then lower d), 1 = lookahead (max forced run)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXK 4100
#define MAXM (2*MAXK+4)
static unsigned char *A[MAXM];
static int len_[MAXM];
static int K=0;
static unsigned char E[MAXK];
static int a0(int t){return t&1;}
static void push(int e){
  E[K]=e; K++;
  int T=2*K;                 // a_1 known for t<T
  // a_1
  A[1][T-2]=e; A[1][T-1]=1; len_[1]=T;
  for(int m=1;m<T;m++){
    // a_{m+1} entries t < T-m  (len = T-m)
    int need=T-m; int have=len_[m+1];
    for(int t=have;t<need;t++){
      int prev = (m==1)? a0(t) : A[m-1][t];
      A[m+1][t]=A[m][t+1]^(A[m][t]|prev);
    }
    len_[m+1]=need;
  }
}
static void pop(void){
  K--; int T=2*K;
  len_[1]=T;
  for(int m=1;m<=T+1;m++){ int need=T-m; len_[m+1]= need>0?need:0; }
  len_[T+2]=0; len_[T+3]=0;
}
static int y(int m){ return A[m][0]; }
static int digit(int j){ return y(2*j+1) | (y(2*j+2)<<1); }
static int legal(int e){ // appending e keeps no 00 and no 11111
  if(K>=1 && e==0 && E[K-1]==0) return 0;
  if(e==1 && K>=4 && E[K-1]&&E[K-2]&&E[K-3]&&E[K-4]) return 0;
  return 1;
}
// forced run: from current state (K letters), extend by e_j=g_j while legal and digit==0; return count, restore.
static int forced_run(int cap){
  int r=0;
  while(r<cap && K<MAXK-1){
    int j=K; int ok=0;
    for(int e=0;e<2;e++){ if(!legal(e)) continue; push(e); if(digit(j)==0){ok=1;break;} pop(); }
    if(!ok) break;
    r++;
  }
  for(int i=0;i<r;i++) pop();
  return r;
}

static long hist[1000]; static int bestr=-1; static char bestw[64]; static char cur[64];
static void dfs(int depth,int W,int cap){
  if(depth==W){ int r=forced_run(cap); if(r>=999)r=999; hist[r]++; if(r>bestr){bestr=r;memcpy(bestw,cur,W);bestw[W]=0;} return; }
  for(int e=0;e<2;e++){ if(!legal(e)) continue; push(e); cur[depth]='0'+e; dfs(depth+1,W,cap); pop(); }
}
static int readfile(const char*fn,char*buf,int max){FILE*f=fopen(fn,"r");int ch,n=0;while((ch=fgetc(f))!=EOF&&n<max){if(ch=='0'||ch=='1')buf[n++]=ch-'0';}fclose(f);return n;}
int main(int argc,char**argv){
  for(int m=0;m<MAXM;m++){A[m]=calloc(2*MAXK+4,1);len_[m]=0;}


  if(!strcmp(argv[1],"kill")){ // kill <J> <W> <cap>: rounds of exhaustive W-letter lookahead, commit best suffix + forced zero run
    int J=atoi(argv[2]); int W=atoi(argv[3]); int cap=atoi(argv[4]); int round=0;
    FILE*fe=fopen("kill.e","w"); FILE*fd=fopen("kill.digits","w");
    while(K<J-W-cap){
      int start=K; bestr=-1; memset(hist,0,sizeof hist); dfs(0,W,cap);
      for(int i=0;i<W;i++){ int j=K; push(bestw[i]-'0'); fprintf(fd,"%d %d\n",j,digit(j)); }
      int r=0;
      while(r<cap){ int j=K,ok=0; for(int e=0;e<2;e++){ if(!legal(e))continue; push(e); if(digit(j)==0){ok=1;break;} pop(); }
        if(!ok)break; fprintf(fd,"%d 0\n",j); r++; }
      // collapse at j=K: inspect both letters
      int j=K; int dd[2]={-1,-1}; for(int e=0;e<2;e++){ if(!legal(e))continue; push(e); dd[e]=digit(j); pop(); }
      int g = -1; for(int e=0;e<2;e++){ push(e); if((digit(j)&1)==0) g=e; pop(); }
      const char*cause = !legal(g) ? "forced letter illegal" : "even check G=1";
      printf("round %d start %d suffix %s forced_run %d collapse_j %d g_j %d digits(e0,e1) %d %d cause %s\n",round,start,bestw,r,j,g,dd[0],dd[1],cause);
      round++;
    }
    for(int i=0;i<K;i++) fputc('0'+E[i],fe); fclose(fe); fclose(fd); return 0;
  }
  if(!strcmp(argv[1],"exhaust")){ // exhaust <efile> <prefixlen> <W> <cap>
    static char buf[MAXK]; int n=readfile(argv[2],buf,MAXK-1); int P=atoi(argv[3]); int W=atoi(argv[4]); int cap=atoi(argv[5]);
    if(P>n)P=n; for(int j=0;j<P;j++) push(buf[j]);
    dfs(0,W,cap);
    printf("prefix %d W %d best_forced_run %d suffix %s\nhist:",P,W,bestr,bestw);
    for(int r=0;r<1000;r++) if(hist[r]) printf(" %d:%ld",r,hist[r]); printf("\n"); return 0;
  }
  if(!strcmp(argv[1],"sens")){ // sens <efile> <j>: which e_i (i<=j) change odd/even cell of d_j (as Boolean functions)
    static char buf[MAXK]; readfile(argv[2],buf,MAXK-1); int j=atoi(argv[3]);
    for(int i=0;i<=j;i++) push(buf[i]); int d0=digit(j); for(int i=0;i<=j;i++) pop();
    int no=0,ne=0,mino=-1,mine=-1;
    printf("j %d base odd %d even %d\n",j,d0&1,d0>>1);
    for(int f=0;f<=j;f++){ for(int i=0;i<=j;i++) push(i==f?1-buf[i]:buf[i]); int d=digit(j); for(int i=0;i<=j;i++) pop();
      if((d^d0)&1){no++; if(mino<0)mino=f;} if((d^d0)&2){ne++; if(mine<0)mine=f;} }
    printf("odd cell sensitive to %d of %d letters (smallest index %d); even cell sensitive to %d (smallest index %d)\n",no,j+1,mino,ne,mine);
    return 0;
  }
  if(!strcmp(argv[1],"fixed")){
    FILE*f=fopen(argv[2],"r"); int ch; int n=0; static char buf[MAXK];
    while((ch=fgetc(f))!=EOF && n<MAXK-1){ if(ch=='0'||ch=='1') buf[n++]=ch-'0'; }
    for(int j=0;j<n;j++){ push(buf[j]); int d=digit(j); printf("%d %d %d %d\n",j,buf[j],d&1,d>>1); }
    return 0;
  }
  if(!strcmp(argv[1],"greedy")){
    int J=atoi(argv[2]); int pol=atoi(argv[3]); int cap=argc>4?atoi(argv[4]):400;
    for(int j=0;j<J;j++){
      int best=-1,bd=99,br=-1; int info[2][3];
      for(int e=0;e<2;e++){
        info[e][0]=legal(e); info[e][1]=-1; info[e][2]=-1;
        if(!info[e][0]) continue;
        push(e); int d=digit(j); info[e][1]=d;
        int r= (pol==1)? (d==0? 1+forced_run(cap) : 0) : 0;
        info[e][2]=r; pop();
        if(pol==0){ if(d<bd){bd=d;best=e;} }
        else { if(r>br || (r==br && d<bd)){br=r;bd=d;best=e;} }
      }
      push(best);
      // j chosen letter digit | e0: legal digit run | e1: legal digit run
      printf("%d %d %d | %d %d %d | %d %d %d\n",j,best,digit(j),info[0][0],info[0][1],info[0][2],info[1][0],info[1][1],info[1][2]);
    }
    return 0;
  }
  return 1;
}
