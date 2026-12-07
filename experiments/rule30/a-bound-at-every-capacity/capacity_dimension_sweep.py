"""Where the number of free repetition parameters grows, capacity by capacity.

The capacity node's route is killed partly on "the dimension of the language
expands with capacity", and the tracked evidence for it is two points:
capacity-17-language.json has one independent repetition parameter and
capacity-32-language.json has two. This runs the same decomposition at every
cap from 1 upward and records the first cap at which each parameter count
appears, so the growth is located rather than inferred from two samples.

Control: at caps 17 and 32 the decomposition must reproduce the tracked JSON
exactly in every field except source_sha256, which records script hashes and
is not a result. That fires if the imported code has drifted from what wrote
the tracked files.

It calls decompose() and verify_language() directly and writes only its own
log. The script's CLI would write capacity-{K}-language.json into the shared
experiments/rule30 directory for every K, two of which are tracked.
"""
import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
RULE30 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RULE30))

from capacity_language_decomposition import decompose, verify_language

TRACKED = {17: RULE30 / 'capacity-17-language.json', 32: RULE30 / 'capacity-32-language.json'}


def summarize(cap):
    states, edges, patterns, live = decompose(cap)
    verification = verify_language(cap, patterns)
    return {'capacity_cap': cap, 'states': states, 'edges': edges, 'coaccessible_states': live,
            'patterns': patterns, 'verification': verification,
            'max_independent_repetition_parameters':
                max(sum(isinstance(p, dict) for p in r['parts']) for r in patterns),
            'capacities_present': sorted({r['capacity'] for r in patterns})}


def main(max_cap):
    t0 = time.monotonic()
    control = {}
    for cap, path in TRACKED.items():
        stored = json.loads(path.read_text())
        fresh = summarize(cap)
        keys = [k for k in fresh]
        control[cap] = all(json.loads(json.dumps(fresh[k])) == stored[k] for k in keys)
    if not all(control.values()):
        raise SystemExit('CONTROL FAILED: decomposition does not reproduce tracked JSON: %s' % control)

    rows, first_at = [], {}
    for cap in range(1, max_cap + 1):
        s = summarize(cap)
        dim = s['max_independent_repetition_parameters']
        first_at.setdefault(dim, cap)
        rows.append({'cap': cap, 'max_independent_parameters': dim,
                     'all_lengths': s['verification'].get('all_lengths'),
                     'patterns': len(s['patterns']), 'states': len(s['states']),
                     'edges': len(s['edges'])})
    print(json.dumps({
        'control_reproduces_tracked_caps_17_32': control,
        'first_cap_with_parameter_count': {str(k): v for k, v in sorted(first_at.items())},
        'every_cap_verified_all_lengths': all(r['all_lengths'] for r in rows),
        'rows': rows,
        'seconds': round(time.monotonic() - t0, 1),
        'scope': ('Exact decomposition at every cap 1..%d. Where the parameter count steps up is '
                  'measured; that it keeps stepping past cap %d is not claimed.' % (max_cap, max_cap)),
    }, indent=1))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 128)
