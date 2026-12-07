/* two_scale_H.c: two_scale.c with the C'-failure condition replaced by the H-failure condition, joint on the two laps:
   at every lower position the number of frozen tracks among the four (mu/nu on both laps) at level j+R is EVEN,
   i.e. the quarter-period coset sums of 1_(Z_(j+R)) all vanish, i.e. ord(1_(Z_(j+R))) >= q, i.e. ord(d_(j+R+1)) >= q-1.
   No failing walk => H at level j+R+1 (ord(d_(j+R+1)) <= q-2, which implies C' at level j+R) for every period.
   Original header: C port of two_scale_general.py: product automaton (upper run at 2h, lower run of length Rp at h, free lowest gap
   word), parity-lifted, Tarjan SCC, twisted closure (U1,U2,L,0) ~ (U2,U1,L with rho' flipped,target).
   Usage: ./two_scale R Rp [all]   ("all" = no failure condition: positive control, counts closed-walk starts). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int R, Rp, ALL;
static int advance(int col, int n, int base, int bg){ int nw=0, p2=bg, p1=base; for(int i=0;i<n;i++){int cur=(col>>i)&1; nw|=(cur^(p1|p2))<<i; p2=p1; p1=cur;} return nw; }
static int frozen(int col, int base, int lvl){ int a=(col>>(lvl-1))&1; int b= lvl==1? base : (col>>(lvl-2))&1; return (a==0&&b==0); }
static int failure_ok(int mu,int nu){ return frozen(mu,0,R)==frozen(nu,1,R); }
static int freeze_par(int mu,int nu){ int v=0; for(int i=1;i<R;i++) v|=(frozen(mu,0,i)^frozen(nu,1,i))<<(i-1); return v; }
static int lower_letter(int col,int base){ int top=(col>>(Rp-1))&1; int second= Rp==1? base : (col>>(Rp-2))&1; return top?2:(second?1:0); }
static int NC, NL, NPAR, UF, B_UT1, B_LT, B_LT1, LF0; static int64_t N; static uint32_t target;
static int *cmu, *cnu, *cidx;
static inline int64_t enc(int u1,int u2,int L,int par){ return ((((int64_t)u1*NC+u2)*NL+L)<<NPAR)|par; }
static inline int encL(int a,int b,int rho,int fl){ return ((((b<<Rp)|a)<<1|rho)<<1)|fl; }
/* successors: up to 3 */
static int succs(int64_t node, int64_t *out){
  int par = node & ((1<<NPAR)-1); int64_t rest = node>>NPAR; int L = rest%NL; rest/=NL; int u2=rest%NC; int u1=rest/NC;
  int fl=L&1, rho=(L>>1)&1, cc=L>>2, acol=cc&((1<<Rp)-1), bcol=cc>>Rp; int cnt=0;
  for(int ell=0; ell<3; ell++){
    if(fl==1 && ell!=2) continue;
    int la, lb;
    if(Rp==0){ la = (ell==2)?1:0; lb=2; } else { la=lower_letter(acol,0); lb=lower_letter(bcol,1); }
    int l1 = rho==0? la: lb, l2 = rho==1? la: lb;
    int mu=cmu[u1], nu=cnu[u1], m2, n2; int fp1=freeze_par(mu,nu);
    if(l1==0){ m2=advance(mu,R,0,0); n2=advance(nu,R,1,0);} else { int b=l1==2; m2=advance(nu,R,1,b); n2=advance(mu,R,0,b);} 
    int fz1=frozen(m2,0,R)^frozen(n2,1,R); int v1=cidx[(m2<<R)|n2];
    mu=cmu[u2]; nu=cnu[u2]; int fp2=freeze_par(mu,nu);
    if(l2==0){ m2=advance(mu,R,0,0); n2=advance(nu,R,1,0);} else { int b=l2==2; m2=advance(nu,R,1,b); n2=advance(mu,R,0,b);} 
    int fz2=frozen(m2,0,R)^frozen(n2,1,R); if(!ALL && (fz1^fz2)) continue; int v2=cidx[(m2<<R)|n2];
    int dpar = fp1^fp2; if(l1==2) dpar^=1<<B_UT1; if(l2==2) dpar^=1<<B_UT1; if(ell!=0) dpar^=1<<B_LT; if(ell==2) dpar^=1<<B_LT1;
    for(int i=1;i<=Rp;i++) dpar ^= (frozen(acol,0,i)^frozen(bcol,1,i))<<(LF0+i-1);
    int a2,b2,rho2; if(ell==0){ a2=advance(acol,Rp,0,0); b2=advance(bcol,Rp,1,0); rho2=rho; } else { int beta=ell==2; a2=advance(bcol,Rp,1,beta); b2=advance(acol,Rp,0,beta); rho2=rho^1; }
    int fl2 = ell==1;
    out[cnt++] = enc(v1,v2,encL(a2,b2,rho2,fl2),par^dpar);
  }
  return cnt;
}
int main(int argc,char**argv){
  R=atoi(argv[1]); Rp=atoi(argv[2]); ALL = argc>3 && strcmp(argv[3],"all")==0;
  int all=1<<(2*R); cmu=malloc(all*sizeof(int)); cnu=malloc(all*sizeof(int)); cidx=malloc(all*sizeof(int)); NC=0;
  for(int mu=0;mu<(1<<R);mu++) for(int nu=0;nu<(1<<R);nu++){ cidx[(mu<<R)|nu]=-1; if(1){ cmu[NC]=mu; cnu[NC]=nu; cidx[(mu<<R)|nu]=NC++; } }
  UF=R-1; B_UT1=UF; B_LT=UF+1; B_LT1=UF+2; LF0=UF+3; NPAR=LF0+Rp;
  target = (1u<<B_LT) | (Rp==0 ? (1u<<B_LT1) : 0) | (Rp>=1 ? (1u<<(LF0+Rp-1)) : 0);
  NL=(1<<(2*Rp))*4; N=(int64_t)NC*NC*NL<<NPAR;
  fprintf(stderr,"R=%d Rp=%d%s: NC=%d NL=%d NPAR=%d N=%lld\n",R,Rp,ALL?" (all)":"",NC,NL,NPAR,(long long)N);
  int32_t *idx=malloc(N*4), *low=malloc(N*4), *comp=malloc(N*4); uint8_t *onst=calloc(N,1);
  if(!idx||!low||!comp||!onst){fprintf(stderr,"alloc failed\n"); return 2;}
  for(int64_t i=0;i<N;i++){ idx[i]=-1; comp[i]=-1; }
  int64_t *stack=malloc(N*8); int64_t sp=0; int32_t counter=0, ncomp=0;
  /* call stack frames: node, successor list (<=3), next index */
  int64_t *fnode=malloc(N*8); int64_t *fsucc=malloc(N*8*3); int8_t *fpos=malloc(N), *fcnt=malloc(N); int64_t fp=0;
  for(int64_t root=0; root<N; root++){
    if(idx[root]!=-1) continue;
    fnode[fp]=root; fcnt[fp]=succs(root,&fsucc[fp*3]); fpos[fp]=0; fp++;
    idx[root]=low[root]=counter++; stack[sp++]=root; onst[root]=1;
    while(fp>0){
      int64_t v=fnode[fp-1]; int adv=0;
      while(fpos[fp-1]<fcnt[fp-1]){
        int64_t w=fsucc[(fp-1)*3+fpos[fp-1]]; fpos[fp-1]++;
        if(idx[w]==-1){ idx[w]=low[w]=counter++; stack[sp++]=w; onst[w]=1; fnode[fp]=w; fcnt[fp]=succs(w,&fsucc[fp*3]); fpos[fp]=0; fp++; adv=1; break; }
        else if(onst[w]){ if(idx[w]<low[v]) low[v]=idx[w]; }
      }
      if(adv) continue;
      fp--;
      if(fp>0){ int64_t u=fnode[fp-1]; if(low[v]<low[u]) low[u]=low[v]; }
      if(low[v]==idx[v]){ for(;;){ int64_t w=stack[--sp]; onst[w]=0; comp[w]=ncomp; if(w==v) break; } ncomp++; }
    }
  }
  int64_t hits=0; int64_t ex[3][3]; int nex=0; char fn[64]; snprintf(fn,64,"hitsH_%d_%d%s.txt",R,Rp,ALL?"_all":""); FILE*hf=fopen(fn,"w");
  for(int u1=0;u1<NC;u1++) for(int u2=0;u2<NC;u2++) for(int L=0;L<NL;L++){
    if(comp[enc(u1,u2,L,0)]==comp[enc(u2,u1,L^2,target)]){ if(nex<3){ex[nex][0]=u1;ex[nex][1]=u2;ex[nex][2]=L;nex++;} hits++; fprintf(hf,"%d %d %d %d %d\n",cmu[u1],cnu[u1],cmu[u2],cnu[u2],L); }
  }
  fclose(hf);
  printf("R=%d Rp=%d%s: SCCs %d; ",R,Rp,ALL?" (all)":"",ncomp);
  if(ALL) printf("twisted closed walks from %lld of %lld start states\n",(long long)hits,(long long)NC*NC*NL);
  else if(hits) { printf("H FAILURE WALK EXISTS (even frozen-track count at every lower position) at upper position %d with lower run length %d: %lld starts, e.g.",R,Rp,(long long)hits); for(int i=0;i<nex;i++) printf(" ((%d,%d),(%d,%d),L=%lld)",cmu[ex[i][0]],cnu[ex[i][0]],cmu[ex[i][1]],cnu[ex[i][1]],(long long)ex[i][2]); printf("\n"); }
  else printf("no failing walk: H holds at level j+%d+1 (hence C' at position %d) for every period when the preceding run has length exactly %d\n",R,R,Rp);
  return 0;
}
