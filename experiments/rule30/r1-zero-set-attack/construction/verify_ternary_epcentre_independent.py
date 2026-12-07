"""Independent CNF/path/endpoint replay for the ternary any-EP-centre class.

The producer supplies variable numbering and a comparison formula only.
All expected clauses, coordinate paths and endpoint relations are rebuilt.
"""
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys

from direct_dfa_ternary_epcentre_synthesis import build
from verify_ternary_result_independent import path,axis_state
from memory2_pair_extension import FWD
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'r1-isolated-column'))
from radix_endpoint_independent import independent
from drat_trim import drat_trim

HERE=Path(__file__).resolve().parent


def main():
    source=HERE/'direct-dfa-base3-N3-T3-q7-any-epcentre.json'
    data=json.loads(source.read_text())
    old_source=HERE/data['import_source']
    assert hashlib.sha256(old_source.read_bytes()).hexdigest()==data['import_source_sha256']
    old=json.loads(old_source.read_text())
    synth,seed,imported=build(old_source)
    assert (data['radix'],data['states'],data['lookup_period'],data['spatial'],data['rule'])==(3,3,3,7,30)
    names=synth.cnf.variables
    assert not any(name[0]=='clock' for name in names)
    clauses=set()
    def add(*values):
        values=set(values)
        if not any(-v in values for v in values):clauses.add(tuple(sorted(values)))
    def onehot(values):
        add(*values)
        for a,b in itertools.combinations(values,2):add(-a,-b)
    add(synth.true)
    preceding=[]
    for row in synth.delta:
        for options in row:
            onehot(options)
            add(-options[2],*(previous[1] for previous in preceding))
            preceding.append(options)
    add(synth.delta[0][0][0])
    for p in range(3):
        for x in(0,1):
            for q in range(3):
                v=synth.composed[p,x,q]
                for target in range(3):
                    selected=synth.delta[q][3*p+x][target]
                    out=synth.outputs[p][x][target]
                    add(-selected,-v,out)
                    add(-selected,v,-out)
        for a,b in itertools.combinations(range(3),2):
            selector=synth.selectors[p,a,b]
            add(-selector,-synth.composed[p,0,a])
            add(-selector,-synth.composed[p,0,b])
            add(-selector,synth.composed[p,1,a],synth.composed[p,1,b])
            add(-selector,-synth.composed[p,1,a],-synth.composed[p,1,b])
    endpoint_cache={}
    endpoint_count=0
    assert len(data['axis_records'])==6561
    for rest,record in zip(itertools.product(range(3),repeat=8),data['axis_records']):
        flat=(0,)+rest
        axis=tuple(tuple(flat[3*q+d] for d in range(3)) for q in range(3))
        assert [list(row) for row in axis]==record['axis']
        exact,_=independent(axis)
        assert exact=={tuple(item['states']) for item in record['exact']['pairs']}
        endpoint_cache[axis]=exact
        endpoint_count+=len(exact)
        pairs=sorted({tuple(sorted(pair)) for pair in exact if pair[0]!=pair[1]})
        assert [list(pair) for pair in pairs]==record['unordered_pairs']
        guards=[-synth.delta[q][3*d][axis[q][d]] for q in range(3) for d in range(3)]
        for p in range(3):
            for a,b in pairs:
                ca,cb=synth.composed[p,0,a],synth.composed[p,0,b]
                add(*guards,-ca,cb)
                add(*guards,ca,-cb)
        add(*guards,*(synth.selectors[p,a,b] for p in range(3) for a,b in pairs))
    def ground(t,x):
        if (t,x)==(0,0):return [synth.true,-synth.true,-synth.true]
        return [names['ground_state',t,x,q] for q in range(3)]
    for t,x in sorted({name[1:3] for name in names if name[0]=='ground_state'}):
        row,parent=ground(t,x),ground(t//3,x//3)
        onehot(row)
        for q in range(3):
            for target in range(3):add(-parent[q],-synth.delta[q][3*(t%3)+x%3][target],row[target])
    for name,out in names.items():
        if name[0]=='ground_output':
            _,t,x=name
            for q,selected in enumerate(ground(t,x)):
                actual=synth.outputs[t%3][x%7][q]
                add(-selected,-out,actual)
                add(-selected,out,-actual)
    for t in range(6):
        for x in range(1,15):
            variables=[names['ground_output',*point] for point in((t,x-1),(t,x),(t,x+1),(t+1,x))]
            for a,b,c in itertools.product((0,1),repeat=3):
                add(*[-v if bit else v for bit,v in zip((a,b,c),variables)],
                    variables[3] if FWD[30](a,b,c) else -variables[3])
    assert (len(names),len(clauses))==seed==(data['seed_variables'],data['seed_clauses'])
    valid_rows=[(*abc,FWD[30](*abc)) for abc in itertools.product((0,1),repeat=3)]
    count=dict(imported_gate_cuts=0,new_gate_cuts=0,paths=0,steps=0,truth_rows=0)
    def replay_cut(cut,model,kind):
        violation=cut['violation']
        assert violation['kind']=='gate'
        t,x=violation['time'],violation['space']
        assert t>=0 and x>=1
        coords=[(t,x-1),(t,x),(t,x+1),(t+1,x)]
        paths=[path(model,*point) for point in coords]
        assert paths==cut['paths']
        values=[item['output'] for item in paths]
        assert values==violation['values']
        selected=cut['selected']
        assert selected==sorted(set(selected)) and selected
        assert all(any(row[i]!=values[i] for i in selected) for row in valid_rows)
        for omitted in selected:
            assert any(all(row[i]==values[i] for i in selected if i!=omitted) for row in valid_rows)
        guards=set()
        for i in selected:
            item=paths[i]
            for q,s,dest in item['steps']:guards.add(synth.delta[q][s][dest])
            out=synth.outputs[item['time']%3][item['space']%7][item['state']]
            guards.add(out if item['output'] else -out)
        assert not any(-v in guards for v in guards)
        assert cut['implicant']==sorted(guards)
        assert cut['clause']==sorted(-v for v in guards)
        assert all(abs(v)<=145 for v in cut['clause'])
        add(*cut['clause'])
        count[kind]+=1
        count['paths']+=4
        count['steps']+=sum(len(item['steps']) for item in paths)
        count['truth_rows']+=8
    expected_import=[i for i,cut in enumerate(old['counterexamples']) if cut['violation']['kind']=='gate']
    assert imported==data['imported_gate_cut_indices']==expected_import
    for i in imported:
        cut=old['counterexamples'][i]
        replay_cut(cut,old['candidates'][cut['candidate']]['model'],'imported_gate_cuts')
    assert clauses==synth.cnf.clauses
    assert (len(names),len(clauses))==(data['base_variables'],data['base_clauses'])
    candidate_pair_checks=seed_checks=0
    for candidate in data['candidates']:
        model,observed=candidate['model'],candidate['observation']
        assert 'clock' not in model
        assert model['transitions'][0][0]==0
        seen=set()
        for row in model['transitions']:
            for target in row:
                assert 0<=target<3 and(target!=2 or 1 in seen)
                seen.add(target)
        axis=tuple(tuple(row[3*d] for d in range(3)) for row in model['transitions'])
        exact=endpoint_cache[axis]
        assert {tuple(item['states']) for item in observed['exact']['pairs']}==exact
        assert observed['centre_eventually_periodic'] and observed['masked_neighbour_aperiodic']
        assert (observed['centre_onset_bound'],observed['centre_period_bound'])==(81,486)
        for item in observed['exact']['pairs']:
            n=item['witness']
            assert n>=27 and [axis_state(axis,n),axis_state(axis,n+162)]==item['states']
            for p in range(3):
                assert path(model,3*n+p,0)['output']==path(model,3*(n+162)+p,0)['output']
                candidate_pair_checks+=1
        witness=observed['witness']
        n,p=witness['coarse_time'],witness['phase']
        times=[3*n+p,3*(n+162)+p]
        assert n>=27 and times==witness['actual_times']
        assert [path(model,t,0)['output'] for t in times]==[0,0]
        assert path(model,times[0],1)['output']!=path(model,times[1],1)['output']
        for t in range(6):
            for x in range(1,15):
                a,b,c,out=[path(model,*point)['output'] for point in((t,x-1),(t,x),(t,x+1),(t+1,x))]
                assert out==FWD[30](a,b,c)
                seed_checks+=1
    assert len(data['candidates'])==data['candidate_count']
    assert len(data['counterexamples'])==data['cut_count']
    for cut in data['counterexamples']:
        replay_cut(cut,data['candidates'][cut['candidate']]['model'],'new_gate_cuts')
    assert (len(names),len(clauses))==(data['variables'],data['clauses'])
    assert data['sat'] is False and data['proof_verified']
    text=f'p cnf {len(names)} {len(clauses)}\n'+''.join(' '.join(map(str,row))+' 0\n' for row in sorted(clauses))
    for relative,digest in data['proof_files'].items():
        artifact=HERE/relative
        assert hashlib.sha256(artifact.read_bytes()).hexdigest()==digest
        if artifact.suffix=='.cnf':
            assert artifact.read_text()==text
            cnf=artifact
        elif artifact.suffix=='.drup':proof=artifact
    checked=subprocess.run([drat_trim(),str(cnf),str(proof)],
                           capture_output=True,text=True,timeout=60)
    assert checked.returncode==0 and 's VERIFIED' in checked.stdout
    sys.path.insert(0,str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    controls=rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in controls)
    report=dict(evidence='C independent exact endpoint, gate import, final CNF and DRUP replay',
                source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                axis_tables=6561,endpoint_pairs=endpoint_count,candidate_count=len(data['candidates']),
                centre_pair_checks=candidate_pair_checks,seed_gate_checks=seed_checks,
                **count,variables=len(names),clauses=len(clauses),
                centre_constraints_imported=0,exact_final_cnf=True,independent_drup_verified=True,
                unchanged_rule90_control=controls,
                scope='Excludes only the padded N3/base3/T3/q7 class with any eventually periodic centre and aperiodic zero-set neighbour.')
    destination=HERE/'direct-dfa-base3-N3-T3-q7-any-epcentre-independent-check.json'
    if destination.exists():assert json.loads(destination.read_text())==report
    else:destination.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
