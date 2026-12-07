"""Axis-first state naming for the binary 2D automatic-diagram class.

Call add_axis_canonical only on a base built with symmetry=False. It
REPLACES whole-alphabet discovery order. Rows outside the axis-reachable
set remain completely unconstrained by this helper.
"""
from collections import deque
import itertools
import json
from pathlib import Path

from pysat.solvers import Glucose3
from memory2_pair_extension import Formula

HERE=Path(__file__).resolve().parent


def add_axis_canonical(synth):
    """Return fresh clauses; select the exact reachable axis size 1..N.

    Preconditions: delta is one-hot, delta[0][0][0] is fixed, and no
    whole-alphabet canonical constraints were installed. Use symmetry=False
    in the existing Synthesis/LeanSynthesis constructor.
    """
    assert not getattr(synth,'axis_first_canonical',False)
    N=len(synth.delta)
    assert all(len(row)==4 for row in synth.delta)
    # Detect the complete old naming family, rather than silently conjoin it.
    old_family=[]
    previous=[]
    for row in synth.delta:
        for options in row:
            for v in range(2,N):
                old_family.append(tuple(sorted(set([-options[v]]+[entry[v-1] for entry in previous]))))
            previous.append(options)
    assert not old_family or not all(clause in synth.cnf.clauses for clause in old_family), \
        'Axis-first naming must replace whole-alphabet naming; construct with symmetry=False.'
    before=set(synth.cnf.clauses)
    selectors={R:synth.cnf.var(('axis_reachable_size',R)) for R in range(1,N+1)}
    synth.cnf.add(*selectors.values())
    for a,b in itertools.combinations(selectors.values(),2):synth.cnf.add(-a,-b)
    for R,selected in selectors.items():
        for q in range(R):
            for symbol in(0,2):
                for target in range(R,N):synth.cnf.add(-selected,-synth.delta[q][symbol][target])
        for target in range(1,R):
            synth.cnf.add(-selected,*(synth.delta[q][symbol][target]
                                      for q in range(target) for symbol in(0,2)))
        earlier=[]
        for q in range(R):
            for symbol in(0,2):
                options=synth.delta[q][symbol]
                for target in range(2,R):
                    synth.cnf.add(-selected,-options[target],*(row[target-1] for row in earlier))
                earlier.append(options)
    synth.axis_first_canonical=True
    synth.axis_size_selectors=selectors
    return sorted(synth.cnf.clauses-before)


def discovery_order(axis):
    """Independent ordinary BFS, without the CNF's flattened conditions."""
    order=[0]
    reached={0}
    for source in order:
        for target in axis[source]:
            if target not in reached:
                reached.add(target)
                order.append(target)
    return order


def rename_model(model):
    delta=model['transitions']
    axis=[[row[0],row[2]] for row in delta]
    reachable=discovery_order(axis)
    order=reachable+[q for q in range(len(delta)) if q not in reachable]
    inverse={old:new for new,old in enumerate(order)}
    result=dict(model)
    result['transitions']=[[inverse[target] for target in delta[old]] for old in order]
    result['outputs']=[[[word[old] for old in order] for word in row] for row in model['outputs']]
    return result,order


class Bare:
    def __init__(self,N):
        self.cnf=Formula()
        self.delta=[[[self.cnf.var(('delta',q,s,v)) for v in range(N)] for s in range(4)] for q in range(N)]
        for row in self.delta:
            for options in row:
                self.cnf.add(*options)
                for a,b in itertools.combinations(options,2):self.cnf.add(-a,-b)
        self.cnf.add(self.delta[0][0][0])


def regression():
    results=[]
    for N in(1,2,3):
        synth=Bare(N)
        fresh=add_axis_canonical(synth)
        checks=0
        accepted={R:0 for R in range(1,N+1)}
        rename_checks=0
        with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
            for rest in itertools.product(range(N),repeat=2*N-1):
                entries=(0,)+rest
                axis=[entries[2*q:2*q+2] for q in range(N)]
                order=discovery_order(axis)
                fixed=[synth.delta[q][2*d][axis[q][d]] for q in range(N) for d in(0,1)]
                expected=order==list(range(len(order)))
                for R,selector in synth.axis_size_selectors.items():
                    actual=solver.solve(assumptions=fixed+[selector])
                    assert actual==(expected and R==len(order))
                    accepted[R]+=int(actual)
                    checks+=1
                # Simultaneously permute a complete core and all its outputs.
                model=dict(period=2,spatial=1,
                           transitions=[[axis[q][0],(q+1)%N,axis[q][1],(q+2)%N] for q in range(N)],
                           outputs=[[[q%2 for q in range(N)]]] * 2,clock=[0,0])
                renamed,permutation=rename_model(model)
                renamed_axis=[[row[0],row[2]] for row in renamed['transitions']]
                assert discovery_order(renamed_axis)==list(range(len(order)))
                renamed_fixed=[synth.delta[q][2*d][renamed_axis[q][d]] for q in range(N) for d in(0,1)]
                assert solver.solve(assumptions=renamed_fixed+[synth.axis_size_selectors[len(order)]])
                for length in range(4):
                    for word in itertools.product(range(4),repeat=length):
                        a=b=0
                        for symbol in word:
                            a=model['transitions'][a][symbol]
                            b=renamed['transitions'][b][symbol]
                        assert permutation[b]==a
                        assert model['outputs'][0][0][a]==renamed['outputs'][0][0][b]
                        rename_checks+=1
        results.append(dict(states=N,labelled_axis_tables=N**(2*N-1),
                            size_condition_checks=checks,accepted_by_axis_size=accepted,
                            transition_word_renaming_checks=rename_checks,
                            added_selectors=N,added_clauses=len(fresh)))
    # Check the intended existing API and protect against accidental conjunction.
    from direct_dfa_observation import LeanSynthesis
    lean=LeanSynthesis(5,4,14,100,30,bound_mode='msb',symmetry=False)
    before=(len(lean.cnf.variables),len(lean.cnf.clauses))
    fresh=add_axis_canonical(lean)
    after=(len(lean.cnf.variables),len(lean.cnf.clauses))
    rejected=False
    try:
        add_axis_canonical(LeanSynthesis(5,4,14,100,30,bound_mode='msb',symmetry=True))
    except AssertionError:
        rejected=True
    assert rejected
    from direct_dfa_check import value,check_centre,check_gates
    model=json.loads((HERE/'direct-dfa-rule90-control.json').read_text())['model']
    renamed,permutation=rename_model(model)
    assert check_centre(renamed)['valid'] and check_gates(renamed,90)['valid']
    scalar=0
    for t,x in itertools.product(range(32),repeat=2):
        assert value(model,t,x)==value(renamed,t,x)
        scalar+=1
    report=dict(evidence='U+C representation change only, no Rule30 conclusion',
                exhaustive_axis_regressions=results,lean_N5_before=before,lean_N5_after=after,
                N5_added_clauses=len(fresh),old_naming_conjunction_rejected=rejected,
                rule90_renaming=dict(permutation=permutation,coordinate_checks=scalar,exact_gates=True))
    output=HERE/'direct-dfa-axis-canonical-regression.json'
    normalized=json.loads(json.dumps(report))
    if output.exists():assert json.loads(output.read_text())==normalized
    else:output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    regression()
