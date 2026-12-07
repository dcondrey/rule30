import random, re, itertools
random.seed(20261130)
def f(a,b,c): return a ^ (b | c)
# singleton evolution as dict-free lists over [-T,T]
T=200
rows=[]; N=T+2; x=1<<N
for t in range(T+1):
    rows.append(x); x=((x<<1)^(x|(x>>1)))
cell=lambda t,p:(rows[t]>>(p+N))&1
c=[cell(t,0) for t in range(T+1)]
res={}
# 8.1 rows
exp=['1','111','11001','1101111','110010001','11011110111','1100100001001','110111100111111','11001000111000001','1101111011001000111','110010000101111011001']
res['8.1 rows 0..10']=all(''.join(str(cell(t,p)) for p in range(-t,t+1))==exp[t] for t in range(11))
res['8.1 supp X10']=sorted(p for p in range(-10,11) if cell(10,p))==[-10,-9,-6,-1,1,2,3,4,6,7,10]
res['8.2 A10,R10']=(''.join(str(cell(10,-j)) for j in range(1,11))=='1000010011', ''.join(str(cell(10,j)) for j in range(1,11))=='1111011001')
w=''.join(str(c[t]) for t in range(10,48))
res['15.1 word = singleton center c10..c47']= w=='00010110010011101011100111010101100001'
# zero-run table at onsets: onset, duration, left/right distance
def runs(lo,hi):
    out=[];t=lo
    while t<hi:
        if c[t]==0 and (t==lo or c[t-1]==1):
            d=0
            while c[t+d]==0: d+=1
            l=next(j for j in range(1,t+2) if cell(t,-j)); r=next(j for j in range(1,t+2) if cell(t,j))
            out.append((t,d,l,r,l==r)); t+=d
        else: t+=1
    return out
tab=runs(10,47)
res['15.1 run table']=tab==[(10,3,1,1,True),(14,1,1,3,False),(17,2,3,2,False),(20,2,4,2,False),(25,1,1,4,False),(27,1,3,1,False),(31,2,4,2,False),(36,1,1,5,False),(38,1,2,1,False),(40,1,1,3,False),(43,4,2,2,True)]
if not res['15.1 run table']: print(tab)
# 1.5 / 18.2: zero-run duration from first reference mismatch, random finite configs
def evolve(cfg,lo,hi,steps):
    # cfg dict pos->bit over [lo,hi], zero outside
    cur=cfg
    for _ in range(steps):
        lo-=1; hi+=1
        cur={p:f(cur.get(p-1,0),cur.get(p,0),cur.get(p+1,0)) for p in range(lo,hi+1)}
    return cur
def aref(r,j): return 0 if j<r else (1 if j==r else j%2)
bad=0; n=0
for trial in range(4000):
    Lw=random.randint(1,14); Rw=random.randint(1,14)
    cfg={p:random.randint(0,1) for p in range(-Lw,Rw+1)}
    cfg[0]=0
    if not any(cfg[p] for p in range(1,Rw+1)): cfg[Rw]=1
    r=next(p for p in range(1,Rw+1) if cfg[p])
    m=next(j for j in range(1,Lw+40) if cfg.get(-j,0)!=aref(r,j))
    # simulate center
    cur=dict(cfg); lo,hi=-Lw,Rw; dur=0
    while cur.get(0,0)==0 and dur<200:
        cur=evolve(cur,lo,hi,1); lo-=1; hi+=1; dur+=1
    n+=1; bad+=(dur!=m)
res['18.2 duration = first reference mismatch (random finite rows)']=(n,bad)
# 26.3 acceptance languages of the inverse transducer
T0=(0,2,3,3); T1=(2,0,1,1)
def run(s,wd):
    for ch in wd: s=(T0 if ch=='0' else T1)[s]
    return s
E=r'10*1(0+1)*1'
L00=rf'0*({E}0*)*'; L01=rf'(0+1)*1{L00}'; L10=rf'0*1{L01}'; L11=L10
bad26=0
for n_ in range(0,15):
    for tup in itertools.product('01',repeat=n_):
        wd=''.join(tup)
        for s,rx in ((0,L00),(1,L01),(2,L10),(3,L11)):
            if (run(s,wd)==0)!=bool(re.fullmatch(rx,wd)): bad26+=1
res['26.3 regexes vs transducer, words <= 14']=bad26
# 14.1 bijection center word -> right half endpoint
def H(cbit,R):
    n=len(R); R=R+[0,0]
    return [cbit ^ (R[0]|R[1])]+[R[i-1]^(R[i]|R[i+1]) for i in range(1,n+1)]
bad14=0
for trial in range(60):
    n=random.randint(1,9); R0=[random.randint(0,1) for _ in range(random.randint(1,8))]
    seen=set()
    for wd in itertools.product((0,1),repeat=n):
        R=list(R0)
        for b in wd: R=H(b,R)
        seen.add(tuple(R[:n][::-1]))
    bad14+=(len(seen)!=2**n)
res['14.1 bijection (60 random right halves)']=bad14
# 52.1 / 46.2: inverse seam on eventually alternating references
def inverse_seam(y,cb,lb,J):
    a=[cb,lb]
    for j in range(1,J):
        a.append(y[j]^(a[j]|a[j-1]))
    return a
A_='1111011011'; B_='1001011011'
bad52=0; cases=0
for M in range(10,23,2):
    for pre in itertools.product((0,1),repeat=M-10):
        for pat in (A_,B_):
            d=[0]+list(pre)+[int(ch) for ch in pat]  # d[1..M]
            J=M+40
            y=[ (j%2)^(d[j] if j<=M else 0) for j in range(J+1)]
            for cb in (0,1):
                for lb in (0,1):
                    a=inverse_seam(y,cb,lb,J)
                    dd=[a[j]^(j%2) for j in range(len(a))]
                    Mp=max(j for j in range(len(dd)) if dd[j]) if any(dd) else None
                    tail=''.join(str(dd[j]) for j in range(Mp-9,Mp+1)) if Mp else ''
                    cases+=1
                    if Mp!=M+4 or tail not in (A_,B_): bad52+=1
res['52.1 M->M+4 with A/B class (M=10..22 even, all prefixes)']=(cases,bad52)
# 46.2: alternating output tail from J forces predecessor alternating from J+4
bad46=0
for trial in range(20000):
    J=random.randint(2,20); y=[random.randint(0,1) for _ in range(J)]+[j%2 for j in range(J,J+40)]
    a=inverse_seam(y,random.randint(0,1),random.randint(0,1),J+39)
    if any(a[j]!=j%2 for j in range(J+4,J+39)): bad46+=1
res['46.2 alternating tail J -> J+4 (random)']=bad46
for k,v in res.items(): print(f'{k}: {v}')
