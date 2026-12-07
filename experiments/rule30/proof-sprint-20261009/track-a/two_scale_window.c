/* Uniform-in-R' abstraction of two_scale.c: the lower run's columns are replaced by a window of its top D levels on
   each track (levels j-D..j-1), with the two levels below the window free at every step (per track: w1 = level j-D-1
   and o = w1 OR level j-D-2, three combinations), swaps at a free set T' of odd size (T'0/T'1 not distinguished),
   rho' toggling on T' with the extra flip per lap, and a position counter modulo 2^m (closure needs length = 0 mod 2^m,
   true for every lower length q = 2^k >= 2^m).  Lower parities: freeze at window levels j-D+1..j-2 even, at j-1 odd
   (the bottom window level's freeze is with w1).  Upper as in two_scale.c.  Over-approximates every run whose
   preceding run has length >= D-1.  Usage: ./two_scale_window R D m [all] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int R, D, M, ALL;
static int frozen(int col,int base,int lvl){ int a=(col>>(lvl-1))&1; int b= lvl==1? base:(col>>(lvl-2))&1; return a==0&&b==0; }
static int advance(int col,int n,int base,int bg){ int nw=0,p2=bg,p1=base; for(int i=0;i<n;i++){int cur=(col>>i)&1; nw|=(cur^(p1|p2))<<i; p2=p1; p1=cur;} return nw; }
static int failure_ok(int mu,int nu){ return frozen(mu,0,R)==frozen(nu,1,R); }
static int freeze_par(int mu,int nu){ int v=0; for(int i=1;i<R;i++) v|=(frozen(mu,0,i)^frozen(nu,1,i))<<(i-1); return v; }
/* window step: win has D bits, bit 0 = level j-D (bottom), bit D-1 = level j-1 (top); below: w1 (level j-D-1), o = w1|w2 */
static int win_step(int win,int w1,int o){ int nw=0; int p2=o /*placeholder*/, p1=w1; /* bottom level steps by o = (j-D-1)|(j-D-2) */
  for(int i=0;i<D;i++){ int cur=(win>>i)&1; int nxt; if(i==0) nxt=cur^o; else nxt=cur^(p1|p2); nw|=nxt<<i; p2=p1; p1=cur; }
  return nw; }
static int win_letter(int win){ int top=(win>>(D-1))&1; int second=(win>>(D-2))&1; return top?2:(second?1:0); }
static int win_freeze_par(int win,int w1){ int v=0; for(int i=0;i<D;i++){ int a=(win>>i)&1; int b= i==0? w1 : (win>>(i-1))&1; v|=(a==0&&b==0)<<i; } return v; }
static int NC, NW, NPAR, B_UT1, B_LT, LF0; static int64_t N; static uint32_t target; static int *cmu,*cnu,*cidx; static int CTR;
static inline int64_t enc(int u1,int u2,int aw,int bw,int rho,int ctr,int par){ return ((((((int64_t)u1*NC+u2)*NW+aw)*NW+bw)*2+rho)*CTR+ctr)<<NPAR|par; }
#define NB (2*9)
static int64_t succ(int64_t node,int k){
  int par=node&((1<<NPAR)-1); int64_t rest=node>>NPAR; int ctr=rest%CTR; rest/=CTR; int rho=rest&1; rest>>=1; int bw=rest%NW; rest/=NW; int aw=rest%NW; rest/=NW; int u2=rest%NC; int u1=rest/NC;
  int swap=k/9; int fa=(k%9)/3, fb=k%3; static const int W1[3]={0,0,1}, O[3]={0,1,1};
  int la=win_letter(aw), lb=win_letter(bw); int l1= rho==0? la: lb, l2= rho==1? la: lb;
  int mu=cmu[u1],nu=cnu[u1],m2,n2; int fp1=freeze_par(mu,nu);
  if(l1==0){m2=advance(mu,R,0,0); n2=advance(nu,R,1,0);} else {int b=l1==2; m2=advance(nu,R,1,b); n2=advance(mu,R,0,b);}
  if(!ALL && !failure_ok(m2,n2)) return -1; int v1=cidx[(m2<<R)|n2];
  mu=cmu[u2]; nu=cnu[u2]; int fp2=freeze_par(mu,nu);
  if(l2==0){m2=advance(mu,R,0,0); n2=advance(nu,R,1,0);} else {int b=l2==2; m2=advance(nu,R,1,b); n2=advance(mu,R,0,b);}
  if(!ALL && !failure_ok(m2,n2)) return -1; int v2=cidx[(m2<<R)|n2];
  int dpar=fp1^fp2; if(l1==2) dpar^=1<<B_UT1; if(l2==2) dpar^=1<<B_UT1; if(swap) dpar^=1<<B_LT;
  dpar ^= (win_freeze_par(aw,W1[fa]) ^ win_freeze_par(bw,W1[fb]))<<LF0;
  int a2=win_step(aw,W1[fa],O[fa]), b2=win_step(bw,W1[fb],O[fb]);
  if(swap){ int t=a2; a2=b2; b2=t; }
  return enc(v1,v2,a2,b2,rho^swap,(ctr+1)%CTR,par^dpar);
}
int main(int argc,char**argv){
  R=atoi(argv[1]); D=atoi(argv[2]); M=atoi(argv[3]); ALL= argc>4 && !strcmp(argv[4],"all"); CTR=1<<M;
  int all=1<<(2*R); cmu=malloc(all*4); cnu=malloc(all*4); cidx=malloc(all*4); NC=0;
  for(int mu=0;mu<(1<<R);mu++) for(int nu=0;nu<(1<<R);nu++){ cidx[(mu<<R)|nu]=-1; if(ALL||failure_ok(mu,nu)){cmu[NC]=mu;cnu[NC]=nu;cidx[(mu<<R)|nu]=NC++;} }
  NW=1<<D; B_UT1=R-1; B_LT=R; LF0=R+1; NPAR=LF0+D;
  target=(1u<<B_LT)|(1u<<(LF0+D-1));
  N=(int64_t)NC*NC*NW*NW*2*CTR<<NPAR;
  fprintf(stderr,"R=%d D=%d m=%d%s: NC=%d NW=%d NPAR=%d N=%lld\n",R,D,M,ALL?" (all)":"",NC,NW,NPAR,(long long)N);
  int32_t *idx=malloc(N*4),*low=malloc(N*4),*comp=malloc(N*4); uint8_t*onst=calloc(N,1); int32_t*stack=malloc(N*4); int32_t*fnode=malloc(N*4); uint8_t*fpos=malloc(N);
  if(!idx||!low||!comp||!onst||!stack||!fnode||!fpos){fprintf(stderr,"alloc failed\n");return 2;}
  for(int64_t i=0;i<N;i++){idx[i]=-1;}
  int64_t sp=0,fp=0; int32_t counter=0,ncomp=0;
  for(int64_t root=0;root<N;root++){
    if(idx[root]!=-1) continue;
    fnode[fp]=root; fpos[fp]=0; fp++; idx[root]=low[root]=counter++; stack[sp++]=root; onst[root]=1;
    while(fp>0){
      int64_t v=fnode[fp-1]; int adv=0;
      while(fpos[fp-1]<NB){ int k=fpos[fp-1]++; int64_t w=succ(v,k); if(w<0) continue;
        if(idx[w]==-1){ idx[w]=low[w]=counter++; stack[sp++]=w; onst[w]=1; fnode[fp]=w; fpos[fp]=0; fp++; adv=1; break; }
        else if(onst[w]){ if(idx[w]<low[v]) low[v]=idx[w]; } }
      if(adv) continue;
      fp--; if(fp>0){ int64_t u=fnode[fp-1]; if(low[v]<low[u]) low[u]=low[v]; }
      if(low[v]==idx[v]){ for(;;){ int64_t w=stack[--sp]; onst[w]=0; comp[w]=ncomp; if(w==v) break; } ncomp++; }
    }
  }
  int64_t hits=0; char fn[64]; snprintf(fn,64,"hits_win_%d_%d_%d%s.txt",R,D,M,ALL?"_all":""); FILE*hf=fopen(fn,"w");
  for(int u1=0;u1<NC;u1++) for(int u2=0;u2<NC;u2++) for(int aw=0;aw<NW;aw++) for(int bw=0;bw<NW;bw++) for(int rho=0;rho<2;rho++){
    if(comp[enc(u1,u2,aw,bw,rho,0,0)]==comp[enc(u2,u1,aw,bw,rho^1,0,target)]){ hits++; fprintf(hf,"%d %d %d %d %d %d %d\n",cmu[u1],cnu[u1],cmu[u2],cnu[u2],aw,bw,rho); } }
  fclose(hf);
  printf("R=%d D=%d m=%d%s: SCCs %d; ",R,D,M,ALL?" (all)":"",ncomp);
  if(ALL) printf("twisted closed walks (length = 0 mod %d) from %lld of %lld start states\n",CTR,(long long)hits,(long long)NC*NC*NW*NW*2);
  else if(hits) printf("C' FAILURE WALK EXISTS (length = 0 mod %d) at upper position %d with window depth %d: %lld starts\n",CTR,R,D,(long long)hits);
  else printf("no failing walk of length = 0 mod %d: C' holds at upper run position %d for every period >= %d when the preceding run has length >= %d\n",CTR,R,4*CTR,D-1);
  return 0;
}
