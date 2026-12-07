/* Single-scale gap automaton (gap_automaton.py) at run position R with extra affine parity laws over the patterns
   (mu_(j+1), mu_(j+2), nu_(j+1), nu_(j+2), letter) read from a file (lines: mask value; pattern index
   ((mu&3)<<2 | (nu&3))*3 + letter, letter 0='.',1=T0,2=T1).  BFS from every failure-ok start over
   (mu, nu, flag, parity) for a closed walk returning with the target parity (len even, |T| odd, |T1| even, freeze
   parities even, each law at its value).  Usage: ./gap_laws R lawsfile [nlaws] */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int R; static uint64_t LAW[64]; static int LV[64]; static int NLAW;
static int advance(int col,int base,int bg){int nw=0,p2=bg,p1=base;for(int i=0;i<R;i++){int cur=(col>>i)&1;nw|=(cur^(p1|p2))<<i;p2=p1;p1=cur;}return nw;}
static int frozen(int col,int base,int lvl){int a=(col>>(lvl-1))&1;int b=lvl==1?base:(col>>(lvl-2))&1;return a==0&&b==0;}
static int failure_ok(int mu,int nu){return frozen(mu,0,R)==frozen(nu,1,R);}
static int freeze_par(int mu,int nu){int v=0;for(int i=1;i<R;i++)v|=(frozen(mu,0,i)^frozen(nu,1,i))<<(i-1);return v;}
int main(int argc,char**argv){
  R=atoi(argv[1]); FILE*f=fopen(argv[2],"r"); NLAW=0; unsigned long long m; int v;
  while(fscanf(f,"%llu %d",&m,&v)==2){LAW[NLAW]=m;LV[NLAW]=v;NLAW++;} fclose(f);
  if(argc>3 && atoi(argv[3])<NLAW) NLAW=atoi(argv[3]);
  int NPAR=3+(R-1)+NLAW; uint32_t target=0b010; for(int i=0;i<NLAW;i++) if(LV[i]) target|=1u<<(3+(R-1)+i);
  uint64_t NS=((uint64_t)1<<(2*R))*2<<NPAR; uint8_t*seen=calloc(NS/8+1,1); uint32_t*queue=malloc(NS*4);
  if(!seen||!queue){fprintf(stderr,"alloc\n");return 2;}
  fprintf(stderr,"R=%d NLAW=%d NPAR=%d states %llu\n",R,NLAW,NPAR,(unsigned long long)NS);
  int found=0;
  for(int mu0=0;mu0<(1<<R)&&!found;mu0++) for(int nu0=0;nu0<(1<<R)&&!found;nu0++){
    if(!failure_ok(mu0,nu0)) continue;
    memset(seen,0,NS/8+1); uint64_t qh=0,qt=0;
    #define ENC(mu,nu,fl,par) ((((uint64_t)(((mu)<<R)|(nu))*2+(fl))<<NPAR)|(par))
    uint64_t s0=ENC(mu0,nu0,0,0); seen[s0>>3]|=1<<(s0&7); queue[qt++]=(uint32_t)s0;
    while(qh<qt&&!found){
      uint64_t s=queue[qh++]; uint32_t par=s&((1u<<NPAR)-1); uint64_t rest=s>>NPAR; int fl=rest&1; rest>>=1; int nu=rest&((1<<R)-1); int mu=rest>>R;
      uint32_t fp=freeze_par(mu,nu)<<3; int pbase=(((mu&3)<<2)|(nu&3))*3;
      for(int letter=0;letter<3;letter++){
        if(fl==1&&letter!=2) continue; if(letter==0&&fl!=0) continue;
        int mu2,nu2,fl2; uint32_t dp=1|fp;
        if(letter==0){mu2=advance(mu,0,0);nu2=advance(nu,1,0);fl2=0;}
        else{int beta=letter==2; int am=advance(mu,0,beta),an=advance(nu,1,beta); mu2=an;nu2=am; fl2=(beta==0); dp|=2|(beta?4:0);}
        if(!failure_ok(mu2,nu2)) continue;
        int p=pbase+letter; for(int i=0;i<NLAW;i++) if((LAW[i]>>p)&1) dp^=1u<<(3+(R-1)+i);
        uint32_t par2=par^dp; uint64_t s2=ENC(mu2,nu2,fl2,par2);
        if(mu2==mu0&&nu2==nu0&&fl2==0&&par2==target){found=1;printf("C' FAILURE WALK with %d laws at position %d: start (%d,%d)\n",NLAW,R,mu0,nu0);break;}
        if(!(seen[s2>>3]&(1<<(s2&7)))){seen[s2>>3]|=1<<(s2&7);queue[qt++]=(uint32_t)s2;}
      }
    }
  }
  if(!found) printf("no closed walk: C' holds at run position %d for every period under the %d laws\n",R,NLAW);
  return 0;
}
