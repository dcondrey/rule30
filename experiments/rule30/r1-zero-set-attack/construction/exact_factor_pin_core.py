"""Extract an inclusion-minimal grouped core for one exact factor instance."""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
from pysat.solvers import Glucose3
from exact_orbit_factor_synthesis import instance
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--radius", type=int, default=4)
    parser.add_argument("--period", type=int, default=4)
    parser.add_argument("--spatial", type=int, default=14)
    args = parser.parse_args()
    ids, clocks, _, gates, centre, neighbour, _, polarity = instance(args.radius,args.period,args.spatial,free_polarity=True)
    groups = []
    def append(label, raw_clauses):
        clauses = set()
        for raw in raw_clauses:
            unique = set(raw)
            if not any(-literal in unique for literal in unique):
                clauses.add(tuple(sorted(unique)))
        groups.append((label,sorted(clauses)))
    for index, gate in enumerate(gates):
        a,b,c,d = [ids[key] for key in gate]
        raw=[]
        for left,mid,right in itertools.product((0,1),repeat=3):
            wanted=left^(mid|right)
            raw.append([-a if left else a,-b if mid else b,-c if right else c,d if wanted else -d])
        append(dict(kind="rule30_gate", index=index, lookup_keys=gate),raw)
    for (phase,source),t in sorted(centre.items()):
        g=ids[phase,0,source]
        append(dict(kind="centre_pin",phase=phase,pattern=source,witness_t=t),[[-g,clocks[phase]],[g,-clocks[phase]]])
    append(dict(kind="zero_phase",phase=args.period-1),[[-clocks[-1]]])
    for (phase,source),t in sorted(neighbour.items()):
        if phase==args.period-1:
            g=ids[phase,1,source]
            raw=[[-g,-polarity],[g,polarity]] if (source>>args.radius)&1 else [[-g,polarity],[g,-polarity]]
            append(dict(kind="neighbour_pin",phase=phase,pattern=source,inputbit=(source>>args.radius)&1,witness_t=t),raw)
    selector_base=polarity+1
    clauses=[[-(selector_base+i),*clause] for i,(_,raw) in enumerate(groups) for clause in raw]
    with Glucose3(bootstrap_with=clauses) as solver:
        assert not solver.solve(assumptions=[selector_base+i for i in range(len(groups))])
        core=sorted(a-selector_base for a in solver.get_core())
        initial=len(core)
        for i in list(core):
            trial=[j for j in core if j!=i]
            if not solver.solve(assumptions=[selector_base+j for j in trial]):
                core=trial
        assert all(solver.solve(assumptions=[selector_base+j for j in core if j!=i]) for i in core)
    core_clauses=sorted(set(c for i in core for c in groups[i][1]))
    with Glucose3(bootstrap_with=core_clauses,with_proof=True) as solver:
        assert not solver.solve()
        proof=solver.get_proof()
    directory=HERE/"exact-orbit-factor-certificates"
    stem=f"R{args.radius}-T{args.period}-q{args.spatial}-minimal-group-core"
    cnf,drup,log=[directory/(stem+ext) for ext in (".cnf",".drup",".drat-trim.log")]
    cnf.write_text(f"p cnf {polarity} {len(core_clauses)}\n"+"".join(" ".join(map(str,c))+" 0\n" for c in core_clauses))
    drup.write_text("\n".join(proof)+"\n")
    checked=subprocess.run([drat_trim(),str(cnf),str(drup)],capture_output=True,text=True,timeout=60)
    log.write_text(checked.stdout+checked.stderr)
    assert checked.returncode==0 and "s VERIFIED" in checked.stdout
    result=dict(evidence="C",radius=args.radius,period=args.period,spatial=args.spatial,groups_total=len(groups),initial_core_groups=initial,minimal_core_groups=len(core),core_clauses=len(core_clauses),inclusion_minimal_group_core=True,proof_verified=True,
        groups=[groups[i][0] for i in core],files={str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (cnf,drup,log)})
    output=HERE/(stem+".json")
    assert not output.exists()
    output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("groups","files")}),flush=True)
    print(json.dumps([g for g in result["groups"] if g["kind"]!="rule30_gate"]),flush=True)


if __name__=="__main__":main()
