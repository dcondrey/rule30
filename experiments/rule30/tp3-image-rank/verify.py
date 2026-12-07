"""Independent exact domain and Farkas audit; no producer or optimizer import."""
import json,sys,hashlib
from collections import deque,Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
A=(((0,0),(7,2),(7,2)),((7,2),(0,0),(6,2)),((6,2),(5,2),(5,2)),((5,2),(6,2),(0,0)),((4,2),(3,1),(3,1)),((3,1),(4,2),(2,1)),((2,1),(1,0),(1,0)),((1,0),(2,1),(4,2)))
L=((1,1,2),(1,-1,2),(1,1,3),(-1,1,3));P=((2,0,0),(2,0,2));B=(0,7)
def frozen(x):return tuple(frozen(a) for a in x) if isinstance(x,list) else x

def source_step(progress,suffix,a):
 if progress==0 and a!=2 or progress==1 and a!=0 or progress==2 and a not in (0,2):return None
 history=suffix+(a,)
 if history[-2:] in ((0,1),(1,1)) or history[-3:]==(2,2,0):return None
 return min(3,progress+1),history[-2:]

def nfa_step(states,out):
 answer=set()
 for state in states:
  if state[0]=='p':
   _,d,pos=state
   if out==P[d][pos]:answer.add(('p',d,pos+1) if pos<2 else ('a',0,(),B[d]))
  else:
   _,progress,suffix,q=state
   for a in range(3):
    nq,e=A[q][a]
    nxt=source_step(progress,suffix,a)
    if e==out and nxt is not None:answer.add(('a',*nxt,nq))
 return frozenset(answer)

def domain_audit(T,F):
 start=(0,frozenset({('p',0,0),('p',1,0)}));seen={start};todo=deque([start]);edges=0
 while todo:
  x,states=todo.popleft()
  accepted=any(st[0]=='a' and st[1]==3 and st[3]==0 for st in states)
  assert (x in F)==accepted,('domain inequivalence',x,states)
  for a in range(3):
   nxt=(T[x][a],nfa_step(states,a));edges+=1
   if nxt not in seen:seen.add(nxt);todo.append(nxt)
 return len(seen),edges

def prefix(case,T):
 prior,first,second=case
 sin=0;q1=B[first];x=0;ins=[];outs=[];sout=0;q2=B[second]
 for a in P[first]:
  outs.append((sout,q2,a));sout=L[sout][a];q2=A[q2][a][0]
 for a in P[prior]:
  ins.append((sin,q1,a));sin=L[sin][a];x=T[x][a]
  q1,e=A[q1][a]
  outs.append((sout,q2,e));sout=L[sout][e];q2=A[q2][e][0]
  assert sin>=0 and sout>=0
 return (q1,q2,sin,sout,x),ins,outs

def graph(case,T,F):
 start,ins,outs=prefix(case,T);seen={start};todo=deque([start]);edges={}
 while todo:
  s=todo.popleft();q1,q2,si,so,x=s;out=[]
  for a in range(3):
   ni=L[si][a]
   nq1,e=A[q1][a];no=L[so][e]
   if ni<0 or no<0:continue
   nq2=A[q2][e][0];t=(nq1,nq2,ni,no,T[x][a]);out.append((t,a,e))
   if t not in seen:seen.add(t);todo.append(t)
  edges[s]=out
 finals={s for s in seen if s[0]==s[1]==0 and s[4] in F}
 reverse={s:[] for s in seen}
 for s,out in edges.items():
  for t,a,e in out:reverse[t].append(s)
 useful=set(finals);todo=deque(finals)
 while todo:
  for s in reverse[todo.popleft()]:
   if s not in useful:useful.add(s);todo.append(s)
 return start,ins,outs,useful,finals,{(s,t,a,e) for s in useful for t,a,e in edges[s] if t in useful}

def constraint(label,graphs):
 kind,*args=label;c=Counter();bound=0
 if kind=='nonnegative':
  key=args[0];assert key[0] in ('constant','weight','terminal');c[key]-=1;return c,0
 case=args[0];prior,first,second=case;start,ins,outs,states,finals,edges=graphs[case]
 if kind=='lower_initial':
  c['constant',first]-=1;c['lower_potential',case,start]-=1
  for e in ins:c['weight',first,*e]-=1
 elif kind=='lower_edge':
  _,s,t,a,e=args;assert (s,t,a,e) in edges
  c['lower_potential',case,s]+=1;c['lower_potential',case,t]-=1
  c['weight',first,s[2],s[0],a]-=1
 elif kind=='lower_terminal':
  _,s=args;assert s in finals;c['lower_potential',case,s]+=1;c['terminal',first,s[2]]-=1
 elif kind=='initial':
  c['constant',second]+=1;c['constant',first]-=1;c['potential',case,start]-=1
  for e in outs:c['weight',second,*e]+=1
  for e in ins:c['weight',first,*e]-=1
 elif kind=='edge':
  _,s,t,a,e=args;assert (s,t,a,e) in edges
  c['potential',case,s]+=1;c['potential',case,t]-=1
  c['weight',second,s[3],s[1],e]+=1;c['weight',first,s[2],s[0],a]-=1
 elif kind=='terminal':
  _,s=args;assert s in finals;c['potential',case,s]+=1
  c['terminal',second,s[3]]+=1;c['terminal',first,s[2]]-=1;bound=-1
 else:raise AssertionError(kind)
 return c,bound

def farkas(witness,graphs):
 total=Counter();rhs=Fraction(0);labels=set()
 for r in witness:
  label=frozen(r['label']);assert label not in labels;labels.add(label)
  w=Fraction(r['weight']);assert w>0
  row,b=constraint(label,graphs)
  for key,value in row.items():total[key]+=w*value
  rhs+=w*b
 assert all(value==0 for value in total.values()),'nonzero matrix sum'
 assert rhs==-1,('wrong rhs',rhs)
 return len(total)

def dfa_equivalence(T,F,U,G):
 seen={(0,0)};todo=deque([(0,0)]);edges=0
 while todo:
  p,q=todo.popleft();assert (p in F)==(q in G)
  for a in range(3):
   target=(T[p][a],U[q][a]);edges+=1
   if target not in seen:seen.add(target);todo.append(target)
 return len(seen),edges

def reduction_audit(r,graphs):
 keys=list(map(frozen,r['rank_keys']));assert len(keys)==len(set(keys))==118
 assert all(k[0] in ('constant','weight','terminal') for k in keys)
 positions={k:i for i,k in enumerate(keys)}
 source={int(i):constraint(frozen(label),graphs) for i,label in r['cut_source_labels'].items()}
 for cut in r['cuts']:
  total=Counter();bound=0
  for row,count in cut['rows']:
   assert isinstance(count,int) and count>0
   terms,rhs=source[row];bound+=count*rhs
   for key,value in terms.items():total[key]+=count*value
  assert all(value==0 for key,value in total.items() if key[0] in ('potential','lower_potential'))
  actual={positions[k]:v for k,v in total.items() if v}
  assert actual=={int(k):v for k,v in cut['coeff'].items()}
  assert bound==cut['rhs']
 total=[Fraction(0)]*118;rhs=Fraction(0);lifted=Counter()
 for entry in r['reduced_witness']:
  i=entry['cut'];w=Fraction(entry['weight']);assert w>0 and 0<=i<len(r['cuts'])
  cut=r['cuts'][i];rhs+=w*cut['rhs']
  for j,a in cut['coeff'].items():total[int(j)]+=w*a
  for row,count in cut['rows']:lifted[row]+=w*count
 assert not any(total) and rhs==-1
 expected={entry['row']:Fraction(entry['weight']) for entry in r['witness']}
 assert dict(lifted)==expected
 for entry in r['witness']:assert entry['label']==r['cut_source_labels'][str(entry['row'])]
 return {'generated_cuts':len(r['cuts']),'reduced_positive_rows':len(r['reduced_witness']),
  'cut_source_rows':len(source),'lifted_positive_rows':len(lifted),'potential_cancellation':'exact'}

def main():
 path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('certificate.json')
 r=json.loads(path.read_text());assert r['status']=='exact_infeasible'
 T=r['x1_dfa']['transitions'];F=set(r['x1_dfa']['finals'])
 # Recompute the table independently from its two-level section recursion.
 root=(0,1,1);section=((0,2),(2,0),(2,1))
 for q,a in product(range(8),range(3)):
  state=a;value=0
  for j in range(3):
   bit=(q>>j)&1;value|=(bit^root[state])<<j;state=section[state][bit]
  assert A[q][a]==(value,state)
 domain_states,domain_edges=domain_audit(T,F)
 raw=r['raw_image_dfa'];min_states,min_edges=dfa_equivalence(raw['transitions'],set(raw['finals']),T,F)
 graphs={case:graph(case,T,F) for case in product(range(2),repeat=3)}
 assert [len(g[3]) for g in graphs.values()]==r['useful_states_per_case']
 columns=farkas(r['witness'],graphs)
 reduction=reduction_audit(r,graphs) if 'cuts' in r else None
 # Deliberately damaged data must not verify.
 bad=json.loads(json.dumps(r['witness']));bad[0]['weight']=str(Fraction(bad[0]['weight'])+1)
 try:farkas(bad,graphs)
 except AssertionError:pass
 else:raise AssertionError('corrupt multiplier accepted')
 badF=F^{0}
 try:domain_audit(T,badF)
 except AssertionError:pass
 else:raise AssertionError('corrupt domain accepted')
 if reduction is not None:
  bad=json.loads(json.dumps(r));bad['cuts'][0]['rows'][0][1]+=1
  try:reduction_audit(bad,graphs)
  except AssertionError:pass
  else:raise AssertionError('corrupt cut accepted')
 out={'status':'PASS','method':'independent exact inverse-image NFA equivalence and direct witness-constraint reconstruction',
 'raw_to_minimized_equivalence_states':min_states,'raw_to_minimized_equivalence_edges':min_edges,
 'image_equivalence_states':domain_states,'image_equivalence_edges':domain_edges,'useful_states_per_case':[len(g[3]) for g in graphs.values()],
 'farkas_nonzero_rows':len(r['witness']),'farkas_referenced_variables':columns,'farkas_rhs':'-1',
 'negative_controls':['corrupt multiplier rejected','corrupt image acceptance rejected'],
 'reduction':reduction,
 'certificate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'checker_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 if reduction is not None:out['negative_controls'].append('corrupt cut multiplicity rejected')
 target=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).with_name('verification.json');target.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
