"""Same rank observer with signed coefficients and exact nonnegative values."""
from pathlib import Path
from fractions import Fraction
import argparse,json,hashlib,time
import build_rank as b

def make_model():
 m,graphs=b.make_model()
 keep=[i for i,label in enumerate(m.labels) if label[0]!='nonnegative']
 m.rows=[m.rows[i] for i in keep];m.rhs=[m.rhs[i] for i in keep];m.labels=[m.labels[i] for i in keep]
 for g in graphs:
  case=g['case'];_,first,_=case
  terms=[(('constant',first),-1),(('lower_potential',case,g['start']),-1)]
  terms += [(('weight',first,*e),-1) for e in g['input_prefix_edges']]
  m.row(terms,0,('lower_initial',case))
  for s in g['states']:
   for target,a,e in g['edges'][s]:
    m.row([(('lower_potential',case,s),1),(('lower_potential',case,target),-1),
     (('weight',first,s[2],s[0],a),-1)],0,('lower_edge',case,s,target,a,e))
  for s in g['terminals']:
   m.row([(('lower_potential',case,s),1),(('terminal',first,s[2]),-1)],0,('lower_terminal',case,s))
 return m,graphs

def solve_limited(m,limit):
 start=time.monotonic();A=m.sparse();rhs=b.base.np.asarray(m.rhs,dtype=float)
 primal=b.base.linprog(b.base.np.zeros(A.shape[1]),A_ub=A,b_ub=rhs,
  bounds=[(None,None)]*A.shape[1],method='highs',options={'time_limit':limit})
 if primal.success:
  values=[Fraction(float(x)).limit_denominator(10**6) for x in primal.x]
  b.base.exact_feasible(m,values)
  return {'status':'exact_feasible','values':[str(x) for x in values]}
 if primal.status!=2:
  return {'status':'unresolved_timeout' if primal.status==1 else 'unresolved_solver_status',
   'solver_status':int(primal.status),'solver_message':primal.message,'stage':'primal'}
 remaining=limit-(time.monotonic()-start)
 if remaining<=0:return {'status':'unresolved_timeout','stage':'before_exact_infeasibility_witness'}
 eq=b.base.vstack([A.transpose(),b.base.csr_matrix(rhs.reshape(1,-1))],format='csr')
 target=b.base.np.zeros(A.shape[1]+1);target[-1]=-1
 dual=b.base.linprog(b.base.np.ones(A.shape[0]),A_eq=eq,b_eq=target,bounds=(0,None),
  method='highs',options={'time_limit':remaining})
 if not dual.success:
  return {'status':'unresolved_timeout' if dual.status==1 else 'unresolved_solver_status',
   'solver_status':int(dual.status),'solver_message':dual.message,'stage':'exact_infeasibility_witness'}
 witness=[(i,Fraction(float(x)).limit_denominator(10**6)) for i,x in enumerate(dual.x) if abs(x)>1e-8]
 bound=b.base.exact_farkas(m,witness)
 return {'status':'exact_infeasible','bound':str(bound),
  'witness':[{'row':i,'weight':str(w),'label':m.labels[i]} for i,w in witness]}

def main():
 parser=argparse.ArgumentParser();group=parser.add_mutually_exclusive_group(required=True)
 group.add_argument('--verify',type=Path);group.add_argument('--output',type=Path);group.add_argument('--describe',action='store_true')
 parser.add_argument('--time-limit',type=float,default=600);args=parser.parse_args();assert args.time_limit>0
 m,graphs=make_model()
 if args.describe:
  print(json.dumps({'model_sha256':m.digest(),'variables':len(m.variables),'inequalities':len(m.rows)}));return
 if args.verify:
  r=json.loads(args.verify.read_text());assert r['model_sha256']==m.digest()
  assert r['variables']==len(m.variables) and r['inequalities']==len(m.rows)
  assert r['status']=='exact_infeasible'
  assert all(w['label'][0]!='nonnegative' for w in r['witness'])
  for w in r['witness']:assert json.loads(json.dumps(m.labels[w['row']]))==w['label']
  bound=b.base.exact_farkas(m,[(w['row'],Fraction(w['weight'])) for w in r['witness']]);assert str(bound)==r['bound']
  print(json.dumps({'status':'PASS','model_sha256':m.digest(),'variables':len(m.variables),'inequalities':len(m.rows),'farkas_rhs':str(bound)}));return
 r=solve_limited(m,args.time_limit)
 r.update({'variables':len(m.variables),'inequalities':len(m.rows),'model_sha256':m.digest(),
 'useful_states_per_case':[len(g['states']) for g in graphs],
 'x1_dfa':{'transitions':b.T,'finals':sorted(b.F)},'raw_image_dfa':{'transitions':b.RAW_T,'finals':sorted(b.RAW_F)},
 'solve_time_limit_seconds':args.time_limit,
 'scope':'Arbitrary rational coefficients in the same running-action rank; nonnegative rank values and strict descent on the exact live X1 domain.',
 'reproducer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
 args.output.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps({k:v for k,v in r.items() if k not in ('witness','values','x1_dfa','raw_image_dfa')}))
if __name__=='__main__':main()
