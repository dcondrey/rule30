"""Independent watched-literal RUP replay; no solver imports."""
from collections import defaultdict
from pathlib import Path
import json
from hashlib import sha256

HERE = Path(__file__).resolve().parent

class RUP:
    def __init__(self, clauses, nvars):
        self.clauses=[];self.active=[];self.watch=defaultdict(list)
        self.units=[];self.bykey=defaultdict(list);self.nvars=nvars
        for c in clauses:self.add(c)
    def add(self,c):
        c=list(dict.fromkeys(c));i=len(self.clauses)
        self.clauses.append(c);self.active.append(True)
        self.bykey[frozenset(c)].append(i)
        if len(c)<=1:self.units.append(i)
        else:
            self.watch[c[0]].append(i);self.watch[c[1]].append(i)
    def delete(self,c):
        ids=self.bykey.get(frozenset(c),[])
        while ids and not self.active[ids[-1]]:ids.pop()
        if ids:self.active[ids.pop()]=False
    def rup(self,c):
        values=[0]*(self.nvars+1);queue=[]
        def push(lit):
            v=abs(lit);val=1 if lit>0 else -1
            if values[v]:return values[v]==val
            values[v]=val;queue.append(lit);return True
        for lit in c:
            if not push(-lit):return True
        for i in self.units:
            if not self.active[i]:continue
            cl=self.clauses[i]
            if not cl or not push(cl[0]):return True
        head=0
        while head<len(queue):
            lit=queue[head];head+=1
            ids=self.watch[-lit];j=0
            while j<len(ids):
                i=ids[j]
                if not self.active[i]:
                    ids[j]=ids[-1];ids.pop();continue
                cl=self.clauses[i]
                if cl[0]!=-lit:
                    assert cl[1]==-lit
                    cl[0],cl[1]=cl[1],cl[0]
                other=cl[1]
                if values[abs(other)]==(1 if other>0 else -1):j+=1;continue
                replacement=-1
                for k in range(2,len(cl)):
                    z=cl[k]
                    if values[abs(z)]!=(1 if z<0 else -1):
                        replacement=k;break
                if replacement>=0:
                    cl[0],cl[replacement]=cl[replacement],cl[0]
                    ids[j]=ids[-1];ids.pop()
                    self.watch[cl[0]].append(i)
                elif not push(other):return True
                else:j+=1
        return False

def independent_cnf(zeros,ones,rule=30,target=(1,0,1,0,1)):
    drive=[0]*zeros+[1]*ones+[0]*zeros
    width=len(drive)+5;nxt=1
    rows=[list(range(1,width+1))];nxt+=width
    clauses=[]
    for wall in drive:
        old=rows[-1];new=list(range(nxt,nxt+len(old)-1));nxt+=len(new)
        for i,y in enumerate(new):
            # Explicit left,center,right assignments; duplicate fixed-wall
            # clauses are avoided by skipping incompatible left inputs.
            for l in [0,1]:
                if i==0 and l!=wall:continue
                for c in [0,1]:
                    for r in [0,1]:
                        antecedent=[]
                        if i>0:antecedent.append(-old[i-1] if l else old[i-1])
                        antecedent +=[-old[i] if c else old[i],-old[i+1] if r else old[i+1]]
                        out=(l^(c|r)) if rule==30 else (l^r)
                        clauses.append(antecedent+[y if out else -y])
        rows.append(new)
    clauses.append([-v if b else v for v,b in zip(rows[-1],target)])
    return clauses,nxt-1


def verify_trace(lines, clauses, nvars):
    checker=RUP(clauses,nvars)
    added=deleted=0; empty=False
    for number,line in enumerate(lines,1):
        fields=line.split()
        if not fields:continue
        if fields[0]=='d':
            assert fields[-1]=='0'
            c=list(map(int,fields[1:-1]));checker.delete(c);deleted+=1
        else:
            assert fields[-1]=='0'
            c=list(map(int,fields[:-1]))
            assert all(0<abs(z)<=nvars for z in c), ('variable range',number)
            assert checker.rup(c), ('invalid RUP addition',number,c)
            checker.add(c);added+=1
            if not c:empty=True
    assert empty, 'missing verified empty clause'
    return {'added_RUP_clauses':added,'deletions':deleted,
            'empty_clause_checked':True}


def must_reject(label, lines, clauses, nvars):
    try:
        verify_trace(lines,clauses,nvars)
    except (AssertionError,ValueError):
        return {'control':label,'rejected':True}
    raise AssertionError(('invalid certificate accepted',label))


def main():
    receipts=[]
    for L in range(1,9):
        path=HERE/'certificates'/f'entry_L{L}.rup'
        clauses,nvars=independent_cnf(22,L)
        receipt=verify_trace(path.read_text().splitlines(),clauses,nvars)
        receipt.update({'ones':L,'zero_updates_each_side':22,
                        'horizon':44+L,'initial_cone_width':49+L,
                        'variables':nvars,'base_clauses':len(clauses),
                        'certificate':str(path.relative_to(HERE)),
                        'certificate_sha256':sha256(path.read_bytes()).hexdigest()})
        receipts.append(receipt)
    path=HERE/'certificates'/'entry_L1.rup'
    lines=path.read_text().splitlines()
    clauses,nvars=independent_cnf(22,1)
    controls=[must_reject('premature empty clause',['0'],clauses,nvars),
              must_reject('remove every final empty clause',
                          [x for x in lines if x.strip()!='0'],clauses,nvars)]
    wrong,n=independent_cnf(22,1,rule=90)
    controls.append(must_reject('Rule90 in place of Rule30',lines,wrong,n))
    wrong,n=independent_cnf(22,1,target=(1,0,1,0,0))
    controls.append(must_reject('wrong target10100',lines,wrong,n))

    # Exact local ingredients of the all-length extension, independently
    # computed from the numbered elementary-rule truth table.
    f=lambda l,c,r:(30>>(4*l+2*c+r))&1
    chain=['10101','00101','11101','00001','10011','01110']
    for left,right in zip(chain,chain[1:]):
        x=list(map(int,left))
        for exterior in (0,1):
            out=''.join(str(f(1 if i==0 else x[i-1],x[i],
                              exterior if i==4 else x[i+1])) for i in range(5))
            assert out==right
    for exterior in (0,1):
        x=[1,0,1,0,1]
        assert [f(0 if i==0 else x[i-1],x[i],
                  exterior if i==4 else x[i+1]) for i in range(5)]==x
    # Identical first m cells alone determine only observations0,...,m-1.
    row0=[0]*7;row1=[0,0,0,1,0,0,0]
    observations=[[],[]]
    for row,obs in ((row0,observations[0]),(row1,observations[1])):
        for t in range(4):
            obs.append(row[0])
            row=[f(0 if i==0 else row[i-1],row[i],row[i+1])
                 for i in range(len(row)-1)]
    assert observations==[[0,0,0,0],[0,0,0,1]]

    # Existing boundary-prefix controllability, applied at T=K+6.
    # Recover the exact controller for a singleton at T, then replay the
    # complete finite-support half-line rather than resetting exterior bits.
    K=22; T=K+6
    target=[0]*(T-1)+[1]
    backwards=[]
    while target:
        n=len(target); previous=[0]*(n+2)
        for i in range(n,0,-1):
            previous[i-1]=target[i-1]^(previous[i]|previous[i+1])
        backwards.append(previous[0])
        target=previous[1:n]
    middle=backwards[::-1]
    assert len(middle)==T and middle[0]==1
    def finite_update(state,wall):
        edge=max(state,default=0)+1
        return {i for i in range(1,edge+1)
                if f(wall if i==1 else int(i-1 in state),
                     int(i in state),int(i+1 in state))}
    state=set()
    for wall in middle:state=finite_update(state,wall)
    assert state=={T}
    for _ in range(K):state=finite_update(state,0)
    assert min(state)==6 and all(i not in state for i in range(1,6))
    middle_control={'outer_zero_length':K,'middle_word':''.join(map(str,middle)),
                    'middle_length':T,'state_after_middle':[T],
                    'final_leftmost_one':min(state),'final_prefix':'00000'}
    result={'status':'pass','finite_certificates':receipts,
            'negative_controls':controls,
            'five_cell_reset_exterior_cases':10,
            'zero_wall_fixed_prefix_exterior_cases':2,
            'finite_cone_endpoint_control':observations,
            'arbitrary_middle_word_counterexample':middle_control,
            'scope':('Exact finite-cone RUP certificates for0^22 1^L 0^22, '
                     'L1..8, over every initial right row. RESULTS.md supplies '
                     'the extension to all positive L, larger zero blocks, '
                     'arbitrary periodic onset, and the center-period family '
                     'exclusion; no claim of all-period P1.'),
            'checker_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),
            'report_sha256':sha256((HERE/'RESULTS.md').read_bytes()).hexdigest()}
    target=HERE/'verification.json'
    target.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':'pass','finite_certificates':len(receipts),
                      'verified_RUP_additions':sum(r['added_RUP_clauses'] for r in receipts),
                      'negative_controls':len(controls),
                      'receipt':str(target)}))

if __name__=='__main__':main()
