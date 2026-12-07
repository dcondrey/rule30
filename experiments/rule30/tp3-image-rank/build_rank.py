"""Rebuild the exact one-step-image rank model, or check its saved certificate."""
from pathlib import Path
import argparse,importlib.util,sys,json,hashlib
from fractions import Fraction
from collections import deque
from itertools import product
from image_dfa import initial,image
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
p=ROOT/'experiments/rule30/tp3-action-rank/action_rank.py'
s=importlib.util.spec_from_file_location('retained_action_rank',p)
base=importlib.util.module_from_spec(s);sys.modules[s.name]=base;s.loader.exec_module(base)
T0,F0=initial();T,F,RAW_T,RAW_F=image(T0,F0)
assert len(T)==27 and len(RAW_T)==45

def case_graph(prior,first,second):
 sin,_qin,in_edges=base.prefix_path(base.PREFIX[prior],first)
 sout,q2,out_edges=base.prefix_path(base.PREFIX[first],second)
 q1=base.BLOCK[first];x=0
 for a in base.PREFIX[prior]:
  x=T[x][a]
  q1,emitted=base.ACTION[a][q1]
  out_edges.append((sout,q2,emitted))
  sout,q2=base.LANGUAGE[sout][emitted],base.ACTION[emitted][q2][0]
  assert sout>=0
 start=(q1,q2,sin,sout,x)
 states={start};queue=deque([start]);edges={}
 while queue:
  state=queue.popleft();q1,q2,sin,sout,x=state;outgoing=[]
  for a in range(3):
   ni=base.LANGUAGE[sin][a]
   if ni<0:continue
   nq1,emitted=base.ACTION[a][q1]
   no=base.LANGUAGE[sout][emitted]
   if no<0:continue
   nq2,_=base.ACTION[emitted][q2]
   target=(nq1,nq2,ni,no,T[x][a]);outgoing.append((target,a,emitted))
   if target not in states:states.add(target);queue.append(target)
  edges[state]=outgoing
 terminals={s for s in states if s[0]==s[1]==0 and s[4] in F}
 reverse={s:[] for s in states}
 for s in states:
  for target,_,_ in edges[s]:reverse[target].append(s)
 useful=set(terminals);queue=deque(sorted(terminals))
 while queue:
  for s in reverse[queue.popleft()]:
   if s not in useful:useful.add(s);queue.append(s)
 return {'case':(prior,first,second),'start':start,'states':sorted(useful),
 'terminals':sorted(terminals),'edges':{s:[e for e in edges[s] if e[0] in useful] for s in sorted(useful)},
 'input_prefix_edges':in_edges,'output_prefix_edges':out_edges}

def make_model():
    model = base.Model()
    graphs = [case_graph(*case) for case in product(range(2), repeat=3)]
    for graph in graphs:
        case = graph['case']
        _, first, second = case
        terms = [(('constant', second), 1), (('constant', first), -1),
                 (('potential', case, graph['start']), -1)]
        terms += [(('weight', second, *e), 1) for e in graph['output_prefix_edges']]
        terms += [(('weight', first, *e), -1) for e in graph['input_prefix_edges']]
        model.row(terms, 0, ('initial', case))
        for s in graph['states']:
            q1, q2, sin, sout = s[:4]
            for target, a, e in graph['edges'][s]:
                model.row([
                    (('potential', case, s), 1),
                    (('potential', case, target), -1),
                    (('weight', second, sout, q2, e), 1),
                    (('weight', first, sin, q1, a), -1),
                ], 0, ('edge', case, s, target, a, e))
        for s in graph['terminals']:
            model.row([
                (('potential', case, s), 1),
                (('terminal', second, s[3]), 1),
                (('terminal', first, s[2]), -1),
            ], -1, ('terminal', case, s))
    # All rank terms are nonnegative; graph potentials are unrestricted.
    for key in tuple(model.variables):
        if key[0] != 'potential':
            model.row([(key, -1)], 0, ('nonnegative', key))
    return model, graphs

def main():
 parser=argparse.ArgumentParser()
 group=parser.add_mutually_exclusive_group(required=True)
 group.add_argument('--verify',type=Path)
 group.add_argument('--output',type=Path)
 args=parser.parse_args()
 model,graphs=make_model()
 if args.verify:
  r=json.loads(args.verify.read_text())
  assert r['model_sha256']==model.digest()
  assert r['variables']==len(model.variables) and r['inequalities']==len(model.rows)
  assert r['x1_dfa']=={'transitions':[list(t) for t in T],'finals':sorted(F)}
  assert r['raw_image_dfa']=={'transitions':[list(t) for t in RAW_T],'finals':sorted(RAW_F)}
  assert r['status']=='exact_infeasible'
  for w in r['witness']:
   assert json.loads(json.dumps(model.labels[w['row']]))==w['label']
  bound=base.exact_farkas(model,[(w['row'],Fraction(w['weight'])) for w in r['witness']])
  assert str(bound)==r['bound']
  print(json.dumps({'status':'PASS','model_sha256':model.digest(),'variables':len(model.variables),'inequalities':len(model.rows),'farkas_rhs':str(bound)}))
  return
 result=base.solve(model)
 result.update({'variables':len(model.variables),'inequalities':len(model.rows),
 'useful_states_per_case':[len(g['states']) for g in graphs], 'model_sha256':model.digest(),
 'x1_dfa':{'transitions':T,'finals':sorted(F)},'raw_image_dfa':{'transitions':RAW_T,'finals':sorted(RAW_F)},
 'reproducer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'scope':'Same retained running-action additive rank restricted to exact raw-word X1=D(L_P); both zero guards retained.'})
 args.output.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ('witness','values','x1_dfa','raw_image_dfa')}))
if __name__=='__main__':main()
