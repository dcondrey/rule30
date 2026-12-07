"""Exact raw-word image DFA of the TP3 zero-tail dual."""
import collections

TABLE = (
 ((0,0),(7,2),(7,2)), ((7,2),(0,0),(6,2)),
 ((6,2),(5,2),(5,2)), ((5,2),(6,2),(0,0)),
 ((4,2),(3,1),(3,1)), ((3,1),(4,2),(2,1)),
 ((2,1),(1,0),(1,0)), ((1,0),(2,1),(4,2)),
)
CAP=10000

def minimize(T,F,start=0):
 cls=[int(i in F) for i in range(len(T))]
 while True:
  ids={};ncls=[]
  for q,row in enumerate(T):
   k=(q in F,*(cls[v]for v in row))
   ncls.append(ids.setdefault(k,len(ids)))
  if ncls==cls:break
  cls=ncls
 reps={c:q for q,c in enumerate(cls)}
 NT=[tuple(cls[v]for v in T[reps[c]])for c in range(len(reps))]
 NF={c for c,q in reps.items()if q in F}
 ns=cls[start]
 # Canonical breadthfirst index.
 seen={ns:0};Q=collections.deque([ns]);out=[];fin=set()
 while Q:
  q=Q.popleft();row=[]
  if q in NF:fin.add(seen[q])
  for v in NT[q]:
   if v not in seen:seen[v]=len(seen);Q.append(v)
   row.append(seen[v])
  out.append(tuple(row))
 return out,fin

def ladvance(q,s):
 if q==-1:return -1
 # states 0=start;1=last0or1;2=one2;3=atleasttwo2
 if (q==1 and s==1)or(q==3 and s==0):return -1
 return 1 if s!=2 else 3 if q in(2,3) else 2

def initial():
 def adv(q,s):
  p,l=q
  nl=ladvance(l,s)
  if nl==-1:return(-1,-1)
  if p==0:return (1,nl)if s==2 else(-1,-1)
  if p==1:return (2,nl)if s==0 else(-1,-1)
  if p==2:return (3,nl)if s in(0,2)else(-1,-1)
  return (p,nl)
 states=[(0,0)];seen={states[0]:0};T=[];F=set()
 for q in states:
  if q[0]==3:F.add(seen[q])
  row=[]
  for s in range(3):
   x=adv(q,s)
   if x not in seen:seen[x]=len(states);states.append(x)
   row.append(seen[x])
  T.append(tuple(row))
 return minimize(T,F)

def image(T,F):
 # DFA state: stage 0,1,2 before forcedprefix, or subset(sourceDFA,actionstate); plusoutputLstate.
 dead=((),-1)
 begin=(('p',0),0)
 def advance(st,s):
  subset,l=st
  nl=ladvance(l,s)
  if nl==-1:return dead
  if subset and subset[0]=='p':
   p=subset[1]
   if p==0:return (('p',1),nl)if s==2 else dead
   if p==1:return (('p',2),nl)if s==0 else dead
   return (((0,0 if s==0 else 7),),nl)if s in(0,2)else dead
  nxt=set()
  for source,q in subset:
   for sym in range(3):
    nq,e=TABLE[q][sym]
    if e==s:nxt.add((T[source][sym],nq))
  if not nxt:return dead
  return tuple(sorted(nxt)),nl
 states=[begin];seen={begin:0};NT=[];NF=set()
 for st in states:
  subset,l=st
  if subset and subset[0]!='p'and any(source in F and q==0 for source,q in subset):NF.add(seen[st])
  row=[]
  for s in range(3):
   x=advance(st,s)
   if x not in seen:
    seen[x]=len(states);states.append(x)
    if len(states)>CAP:raise RuntimeError(('state cap',CAP))
   row.append(seen[x])
  NT.append(tuple(row))
 return (*minimize(NT,NF), NT, NF)

def accepts(T,F,w):
 q=0
 for s in w:q=T[q][s]
 return q in F

def shortest(T,F):
 Q=collections.deque([0]);seen={0:()}
 while Q:
  q=Q.popleft()
  if q in F:return seen[q]
  for s,v in enumerate(T[q]):
   if v not in seen:seen[v]=seen[q]+(s,);Q.append(v)
