import itertools
def F(x):
    n=len(x); return tuple(x[i-1]^(x[i]|x[(i+1)%n]) for i in range(n))
def primitive(w):
    n=len(w); return all(w!=w[k:]+w[:k] for k in range(1,n) if n%k==0)
def runs(w):
    n=len(w); k=next(i for i in range(n) if w[i]==0)
    s=w[k+1:]+w[:k+1]; out=[]; c=0
    for b in s:
        if b: c+=1
        elif c: out.append(c); c=0
    if c: out.append(c)
    return out
bad=0; tot=0
for p in range(2,15):
    pre={}
    for x in itertools.product((0,1),repeat=p): pre.setdefault(F(x),[]).append(x)
    pre2={}
    for x in itertools.product((0,1),repeat=2*p) if p<=10 else []:
        pre2.setdefault(F(x),[]).append(x)
    for w in itertools.product((0,1),repeat=p):
        if sum(w) in (0,p) or not primitive(w): continue
        r=runs(w); n1=sum(1 for L in r if L%3==1); n2=sum(1 for L in r if L%3==2)
        cnt_p=len(pre.get(w,[]))
        if n1>0: pred=('p',1)
        elif n2%2==0: pred=('p',2)
        else: pred=('2p',2)
        tot+=1
        if pred[0]=='p':
            ok = cnt_p==pred[1]
        else:
            ok = cnt_p==0 and (p>10 or len([y for y in pre2.get(w+w,[]) if y[:p]!=y[p:]])==2)
        bad+= not ok
print('mod-3 preimage theorem: words',tot,'violations',bad)
