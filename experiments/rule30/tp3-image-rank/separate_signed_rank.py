from pathlib import Path
from collections import deque,Counter
from fractions import Fraction
from math import lcm
import sys,json,time,hashlib,argparse
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
parser=argparse.ArgumentParser()
parser.add_argument('--output',type=Path,required=True)
parser.add_argument('--time-limit',type=float,default=600)
args=parser.parse_args();assert args.time_limit>0
import build_signed_rank as pack
b=pack.b.base
m,graphs=pack.make_model()
assert m.digest()=='83ea838678e8273654b8079896d18cfbfcc855b8ba1eaa48a018e9ca7c3e2512'
rank=[i for i,key in enumerate(m.variables) if key[0] in ('constant','weight','terminal')]
rpos={j:i for i,j in enumerate(rank)};assert len(rank)==118
freeze=lambda x:tuple(freeze(v) for v in x) if isinstance(x,(list,tuple)) else x
lookup={freeze(label):i for i,label in enumerate(m.labels)}
START=time.monotonic();LIMIT=args.time_limit
rowrank=[tuple((rpos[j],c) for j,c in row.items() if j in rpos) for row in m.rows]

networks=[]
for g in graphs:
 for lower in (False,True):
  case=g['case'];states=g['states'];idx={s:i for i,s in enumerate(states)}
  typ='lower_' if lower else ''
  ir=lookup[(typ+'initial',case)]
  edges=[];out=[[] for _ in states]
  for s in states:
   for t,a,e in g['edges'][s]:
    rid=lookup[(typ+'edge',case,s,t,a,e)]
    edge=(idx[s],idx[t],rid);out[idx[s]].append(len(edges));edges.append(edge)
  terminal={idx[s]:lookup[(typ+'terminal',case,s)] for s in g['terminals']}
  networks.append({'case':case,'lower':lower,'states':states,'start':idx[g['start']],
   'initial':ir,'edges':edges,'out':out,'terminal':terminal})

def dot(row,values):return sum(values[j]*c for j,c in rowrank[row])

def trace(net,node,pred):
 # Return a simple accepted prefix or a positive predecessor cycle.
 seen={};rev=[];v=node
 while v not in seen and pred[v] is not None:
  seen[v]=len(rev);edgeid=pred[v];rev.append(edgeid);v=net['edges'][edgeid][0]
 if v in seen:
  return 'cycle',list(reversed(rev[seen[v]:]))
 assert v==net['start']
 return 'path',list(reversed(rev))

def separate(net,values,den):
 n=len(net['states']);dist=[None]*n;pred=[None]*n;count=[0]*n
 start=net['start'];dist[start]=dot(net['initial'],values)
 todo=deque([start]);queued={start};ew=[dot(e[2],values) for e in net['edges']]
 target=0 if net['lower'] else -den
 relax=0
 while todo:
  if time.monotonic()-START>LIMIT:raise TimeoutError
  s=todo.popleft();queued.remove(s)
  if s in net['terminal'] and dist[s]+dot(net['terminal'][s],values)>target:
   kind,eids=trace(net,s,pred)
   if kind=='cycle':
    assert sum(ew[i] for i in eids)>0
    return [net['edges'][i][2] for i in eids],None
   rows=[net['initial']]+[net['edges'][i][2] for i in eids]+[net['terminal'][s]]
   assert sum(dot(r,values) for r in rows)>target
   return rows,None
  for ei in net['out'][s]:
   _,t,_=net['edges'][ei];value=dist[s]+ew[ei]
   if dist[t] is None or value>dist[t]:
    dist[t]=value;pred[t]=ei;count[t]=count[s]+1;relax+=1
    if count[t]>=n:
     kind,eids=trace(net,t,pred)
     if kind=='cycle':
      assert sum(ew[i] for i in eids)>0
      return [net['edges'][i][2] for i in eids],None
    if t not in queued:todo.append(t);queued.add(t)
 assert all(v is not None for v in dist)
 # Verify each potential inequality directly, including negative cycles.
 assert dist[start]>=dot(net['initial'],values)
 for ei,(s,t,_) in enumerate(net['edges']):assert dist[t]>=dist[s]+ew[ei]
 for s,rid in net['terminal'].items():assert dist[s]+dot(rid,values)<=target
 return None,dist

cuts=[];cutkeys=set()
def add_cut(rows):
 whole=Counter();bound=0;weights=Counter(rows)
 for r,count in weights.items():
  bound+=count*m.rhs[r]
  for j,c in m.rows[r].items():whole[j]+=count*c
 assert all(c==0 for j,c in whole.items() if j not in rpos)
 coeff={rpos[j]:c for j,c in whole.items() if j in rpos and c}
 key=(tuple(sorted(coeff.items())),bound)
 if key in cutkeys:return False
 cutkeys.add(key);cuts.append({'coeff':coeff,'rhs':bound,'rows':sorted(weights.items())});return True

def arrays():
 mat=b.np.zeros((len(cuts),118));rhs=b.np.array([c['rhs'] for c in cuts],dtype=float)
 for i,c in enumerate(cuts):
  for j,v in c['coeff'].items():mat[i,j]=v
 return mat,rhs

def rational_feasible(x):
 for cap in (10**6,10**9,10**12):
  v=[Fraction(float(t)).limit_denominator(cap) for t in x]
  if all(sum(v[j]*a for j,a in c['coeff'].items())<=c['rhs'] for c in cuts):return v
 import sympy as sy
 for tol in (1e-7,1e-9,1e-11):
  equations=[];right=[]
  for c in cuts:
   slack=c['rhs']-sum(float(x[j])*a for j,a in c['coeff'].items())
   if abs(slack)<tol:
    equations.append([c['coeff'].get(j,0) for j in range(118)]);right.append(c['rhs'])
  for j,value in enumerate(x):
   if abs(float(value))<tol:
    equations.append([int(i==j) for i in range(118)]);right.append(0)
  try:solution,free=sy.Matrix(equations).gauss_jordan_solve(sy.Matrix(right))
  except ValueError:continue
  solution=solution.subs({v:0 for v in free})
  v=[Fraction(str(t)) for t in solution]
  if all(sum(v[j]*a for j,a in c['coeff'].items())<=c['rhs'] for c in cuts):return v
 raise AssertionError(('floating candidate has no verified rational reconstruction',max(abs(float(t)) for t in x)))

def reduced_farkas(A,rhs):
 eq=b.np.vstack((A.T,rhs.reshape(1,-1)));target=b.np.zeros(119);target[-1]=-1
 dual=b.linprog(b.np.ones(len(cuts)),A_eq=eq,b_eq=target,bounds=(0,None),method='highs',options={'time_limit':max(1,LIMIT-(time.monotonic()-START))})
 assert dual.success,(dual.status,dual.message)
 for cap in (10**6,10**9,10**12):
  y=[(i,Fraction(float(v)).limit_denominator(cap)) for i,v in enumerate(dual.x) if v>1e-8]
  sums=[Fraction(0)]*118;bound=Fraction(0)
  for i,w in y:
   assert w>0;bound+=w*cuts[i]['rhs']
   for j,a in cuts[i]['coeff'].items():sums[j]+=w*a
  if not any(sums) and bound==-1:break
 else:
  import sympy as sy
  for threshold in (1e-8,1e-10,1e-12,1e-15):
   support=[i for i,v in enumerate(dual.x) if v>threshold]
   equations=[[cuts[i]['coeff'].get(j,0) for i in support] for j in range(118)]
   equations.append([cuts[i]['rhs'] for i in support])
   try:solution,free=sy.Matrix(equations).gauss_jordan_solve(sy.Matrix([0]*118+[-1]))
   except ValueError:continue
   solution=solution.subs({v:0 for v in free})
   candidate=[(i,Fraction(str(v))) for i,v in zip(support,solution) if v]
   if any(w<0 for i,w in candidate):continue
   sums=[Fraction(0)]*118;bound=Fraction(0)
   for i,w in candidate:
    bound+=w*cuts[i]['rhs']
    for j,a in cuts[i]['coeff'].items():sums[j]+=w*a
   if not any(sums) and bound==-1:y=candidate;break
  else:raise AssertionError('no exact reduced Farkas reconstruction')
 lifted=Counter()
 for i,w in y:
  for row,count in cuts[i]['rows']:lifted[row]+=w*count
 witness=sorted((i,w) for i,w in lifted.items() if w)
 assert b.exact_farkas(m,witness)==-1
 # A single changed multiplier must fail the exact frozen-model checker.
 corrupt=witness.copy();corrupt[0]=(corrupt[0][0],corrupt[0][1]+1)
 try:b.exact_farkas(m,corrupt)
 except AssertionError:pass
 else:raise AssertionError('corrupt lifted witness accepted')
 return {'status':'exact_infeasible','bound':'-1',
 'witness':[{'row':i,'weight':str(w),'label':m.labels[i]} for i,w in witness],
 'reduced_witness':[{'cut':i,'weight':str(w)} for i,w in y]}

try:
 values=[Fraction(0)]*118
 for iteration in range(500):
  den=lcm(*(v.denominator for v in values));ints=[int(v*den) for v in values]
  changed=0;potentials=[]
  for net in networks:
   rows,pot=separate(net,ints,den)
   if rows is not None:changed+=int(add_cut(rows))
   potentials.append(pot)
  if iteration%5==0:print(json.dumps({'round':iteration,'cuts':len(cuts),'new':changed,'elapsed':round(time.monotonic()-START,2)}),flush=True)
  if not changed:
   full=[Fraction(0)]*len(m.variables)
   for j,v in zip(rank,values):full[j]=v
   for net,dist in zip(networks,potentials):
    tag='lower_potential' if net['lower'] else 'potential'
    for s,d in zip(net['states'],dist):full[m.indices[(tag,net['case'],s)]]=Fraction(d,den)
   b.exact_feasible(m,full)
   result={'status':'exact_feasible','values':[str(x) for x in full]};break
  A,rhs=arrays()
  primal=b.linprog(b.np.zeros(118),A_ub=A,b_ub=rhs,bounds=[(None,None)]*118,method='highs',options={'time_limit':min(30,max(1,LIMIT-(time.monotonic()-START)))})
  if primal.status==2:result=reduced_farkas(A,rhs);break
  if not primal.success:raise RuntimeError((primal.status,primal.message))
  values=rational_feasible(primal.x)
  if time.monotonic()-START>LIMIT:raise TimeoutError
 else:result={'status':'unresolved_round_limit'}
except TimeoutError:result={'status':'unresolved_timeout'}
result.update({'variables':len(m.variables),'inequalities':len(m.rows),'model_sha256':m.digest(),
 'useful_states_per_case':[len(g['states']) for g in graphs],
 'x1_dfa':{'transitions':pack.b.T,'finals':sorted(pack.b.F)},
 'raw_image_dfa':{'transitions':pack.b.RAW_T,'finals':sorted(pack.b.RAW_F)},
 'rank_coefficient_count':118,'rank_keys':[m.variables[j] for j in rank],
 'cut_source_labels':{str(row):m.labels[row] for cut in cuts for row,count in cut['rows']},
 'cuts':cuts,'rounds':iteration+1,
 'scope':'Signed rational coefficients in the fixed running-action rank, globally bounded below on the exact live X1 domain, with strict descent.',
 'reproducer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
args.output.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('witness','values','cuts','x1_dfa','raw_image_dfa','reduced_witness','rank_keys','cut_source_labels')}),flush=True)
