"""Regenerate complete-cone RUP certificates; verification is separate."""
import ctypes
from pathlib import Path
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent


def build(ones):
    drive=[0]*22+[1]*ones+[0]*22
    width=len(drive)+5
    rows=[list(range(1,width+1))]
    nextvar=width+1
    clauses=[]
    for boundary in drive:
        old=rows[-1]
        new=list(range(nextvar,nextvar+len(old)-1));nextvar+=len(new)
        for i,out in enumerate(new):
            inputs=[old[i],old[i+1]] if i==0 else [old[i-1],old[i],old[i+1]]
            for bits in range(1<<len(inputs)):
                vals=[(bits>>j)&1 for j in range(len(inputs))]
                l,c,r=[boundary,*vals] if i==0 else vals
                value=(30>>(4*l+2*c+r))&1
                clause=[-v if b else v for v,b in zip(inputs,vals)]
                clauses.append(clause+[out if value else -out])
        rows.append(new)
    clauses.append([-v if b else v for v,b in zip(rows[-1],[1,0,1,0,1])])
    with Solver(name='cadical153',bootstrap_with=clauses,with_proof=True) as solver:
        assert not solver.solve(), ('counterexample',ones,solver.get_model())
        # CaDiCaL writes via C stdio. Python-file flushing alone can leave
        # the final proof block buffered and omit the empty clause.
        ctypes.CDLL(None).fflush(None)
        proof=solver.get_proof()
        assert '0' in proof, 'incomplete proof export'
    path=HERE/'certificates'/f'entry_L{ones}.rup'
    path.parent.mkdir(exist_ok=True)
    path.write_text('\n'.join(proof)+'\n')
    print(f'L={ones}: {len(proof)} proof lines written; independent replay required')


if __name__=='__main__':
    for length in range(1,9):build(length)
