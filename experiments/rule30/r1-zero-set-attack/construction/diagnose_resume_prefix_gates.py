"""Finite, independently scalar-replayed prefix-gate diagnostic on saved models."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

import ijson
from direct_dfa_check import value
from direct_dfa_prefix_gates import check_prefix_depth
from memory2_pair_extension import FWD


def run(args):
    outcomes = Counter()
    witnesses = []
    with gzip.open(args.source, 'rb') as stream:
        for index, item in enumerate(ijson.items(stream, 'candidate_models.item')):
            model = item['model']
            assert item['observation']['R1_countermodel_observation']
            for depth in (2, 3):
                result = check_prefix_depth(model, depth, 30)
                if not result['valid']:
                    t, x = result['time'], result['space']
                    observed = [value(model,*coordinate) for coordinate in
                                ((t,x-1),(t,x),(t,x+1),(t+1,x))]
                    assert observed == result['values']
                    assert FWD[30](*observed[:3]) != observed[3]
                    outcomes[f'rejected_at_depth_{depth}'] += 1
                    if len(witnesses)<8 or depth==3:
                        witnesses.append(dict(candidate=index,depth=depth,**result))
                    break
            else:
                outcomes['survives_depth_3'] += 1
                witnesses.append(dict(candidate=index,survives=True))
            if index+1 == args.count:
                break
    assert sum(outcomes.values()) == args.count
    report = dict(evidence='M finite failed-parameter diagnostic, not a class exclusion',
                  source=str(args.source),checked_candidates=args.count,
                  first_rejection_counts=dict(outcomes),witnesses=witnesses,
                  every_failure_scalar_replayed_against_frozen_FWD=True)
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--count',type=int,required=True)
    parser.add_argument('--output',type=Path,required=True)
    run(parser.parse_args())
