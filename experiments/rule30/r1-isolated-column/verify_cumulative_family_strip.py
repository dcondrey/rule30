"""Independently replay the gap-1 seam survivor with scalar truth-table tables."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SEAM = HERE.parent/'family-seam'
sys.path.insert(0, str(SEAM))
from verify_strip import tables, image, fixed
sys.path.insert(0, str(HERE.parent/'ladder-rung2'))
from controls import rule90_control


def measure():
    saved = json.loads((HERE/'cumulative-family-gap1-strip.json').read_text())
    results = []
    for record in saved:
        width, rule = record['width'], record['rule']
        transitions = tables(width, rule)
        rows, counts = fixed(width, '01', transitions)
        assert counts == record['stable_counts']
        assert list(map(int, rows)) == record['stable_set']
        state = image(rows, record['excursion'], transitions)
        sets = [state]
        observed_counts = [len(state)]
        seen = {state.tobytes(): 0}
        for j in range(1, 65):
            state = image(state, '01', transitions)
            sets.append(state)
            observed_counts.append(len(state))
            key = state.tobytes()
            if key in seen:
                repeated = [seen[key], j]
                break
            seen[key] = j
        else:
            raise AssertionError('registered repeat cap reached')
        assert observed_counts == record['return_counts']
        assert repeated == record['repeated_set_indices']
        assert np.array_equal(sets[repeated[0]], sets[repeated[1]])
        results.append(dict(rule=rule, width=width,
                            individual_truth_table_transitions=4*(1<<width),
                            stable_counts=counts, stable_set_matches=True,
                            excursion_then_return_counts=observed_counts,
                            repeated_set_indices=repeated,
                            return_set_sha256=[hashlib.sha256(a.astype('<u4').tobytes()).hexdigest()
                                               for a in sets]))
    controls = rule90_control()
    assert all(r['L90_bijective'] and r['torus_ok'] for r in controls)
    return dict(evidence='C', independent_truth_table_replay=True, records=results,
                unchanged_rule90_control=controls,
                scope='The relaxed width-20 seam return does not go extinct; no full realization follows.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = measure()
    path = HERE/'cumulative-family-gap1-strip-verification.json'
    if args.write:
        assert not path.exists()
        path.write_text(json.dumps(result, indent=2)+'\n')
    else:
        assert result == json.loads(path.read_text())
    print(json.dumps(dict(independent_truth_table_replay=True,
                          rule30_stable_rows=result['records'][0]['stable_counts'][-1],
                          rule30_return_cycle=result['records'][0]['repeated_set_indices'],
                          rule30_return_cycle_cardinality=result['records'][0]['excursion_then_return_counts'][-1],
                          unchanged_rule90_control=True)))


if __name__ == '__main__':
    main()
