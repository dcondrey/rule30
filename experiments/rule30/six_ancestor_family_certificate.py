"""Extend a closed-orbit proof, not a census of k; preserve the previous cap.

Each completed spatial period represents ALL nonnegative k. Success means
no accepted residue remains at some finite temporal depth. An unfinished
period or surviving final residues cannot establish uniform mortality.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import time

from cumulative_history_transfer import signature

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--depth',type=int,default=28)
    parser.add_argument('--period-cap',type=int,default=2**24)
    parser.add_argument('--seconds',type=float,default=120)
    parser.add_argument('--prefix',default='21213')
    parser.add_argument('--body',default='13')
    parser.add_argument('--suffix',default='03')
    parser.add_argument('--initial-tape',default='00')
    parser.add_argument('--output',type=Path,default=HERE/'six-ancestor-family-certificate.json')
    args=parser.parse_args()
    if not 1<=args.depth<=31 or args.period_cap<1 or args.seconds<=0:
        parser.error('Invalid limits')
    if not args.prefix or args.prefix[0] not in '23' or not args.body or any(x not in '0123' for x in args.prefix+args.body+args.suffix):
        parser.error('Invalid periodic family')
    if any(x not in '01' for x in args.initial_tape):
        parser.error('Invalid initial tape')
    started=time.monotonic()
    old_period,accepted,rows=1,{0:''},[]
    archived=json.loads((HERE/'bounded-capacity-language.json').read_text())
    archived_rows=archived['unresolved_21213_family']['rows']
    with tempfile.TemporaryDirectory(prefix='rule30-family-') as tmp:
        binary=Path(tmp)/'orbit'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'six_ancestor_family_orbit.cpp'),'-o',str(binary)],check=True)
        for n in range(1,args.depth+1):
            remaining=args.seconds-(time.monotonic()-started)
            if remaining<=0:
                break
            result=subprocess.run([str(binary),str(n),str(args.period_cap),str(old_period),args.prefix,args.body,args.suffix,str(remaining),
                                   *map(str,sorted(accepted))],capture_output=True,text=True,check=True,timeout=remaining+10)
            row=json.loads(result.stdout)
            if not row['closed']:
                rows.append(row)
                print(json.dumps({k:v for k,v in row.items() if k!='candidates'}),flush=True)
                break
            period=row['period_or_steps']
            assert period%old_period==0 and row['final_column']==row['initial_column']
            following={}
            for k,q in row['candidates']:
                prior=accepted[k%old_period]
                for scalar in '01':
                    tape=prior+scalar
                    if signature(tuple(map(int,tape)))==q:
                        assert k not in following
                        following[k]=tape
            row['accepted_residues']=following
            # Counts repeats in initial '00' plus the further tape explicitly.
            row['max_total_repeats']=max((sum(a==b for a,b in zip((args.initial_tape+t),(args.initial_tape+t)[1:])) for t in following.values()),default=None)
            if (args.prefix,args.body,args.suffix,args.initial_tape)==('21213','13','03','00') and n<=len(archived_rows):
                prior_row=archived_rows[n-1]
                assert period==prior_row['spatial_period_in_13_blocks']
                assert {str(k):v for k,v in following.items()}==prior_row['accepted_residues']
            rows.append(row)
            print(json.dumps({k:v for k,v in row.items() if k!='candidates'}),flush=True)
            old_period,accepted=period,following
            if not accepted:
                break
    proved=bool(rows and rows[-1]['closed'] and not rows[-1]['accepted_residues'])
    payload={'prefix':args.prefix,'body':args.body,'suffix':args.suffix,'initial_scalar_tape':args.initial_tape,
             'uniform_family_mortality_proved':proved,'rows':rows,
             'max_original_successful_updates':rows[-1]['depth']-1+len(args.initial_tape) if proved else None,
             'max_original_repeats':max([sum(a==b for a,b in zip(args.initial_tape,args.initial_tape[1:]))]+[(r.get('max_total_repeats') or 0) for r in rows]),
             'scope':'All k>=0 in this spatial family; not general Z mortality or P1.',
             'limits':vars(args)|{'output':str(args.output)},
             'sources':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        (Path(__file__),HERE/'six_ancestor_family_orbit.cpp',HERE/'cumulative_history_transfer.py')},
             'seconds':time.monotonic()-started}
    args.output.write_text(json.dumps(payload,indent=2)+'\n')
    print(json.dumps({k:v for k,v in payload.items() if k not in ('rows','sources','limits')}),flush=True)


if __name__=='__main__':main()
