"""Complete visible-profile reduction, uniform over all off-axis state counts."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Glucose3
from direct_dfa_clockfree_encoding import HERE, catalog
from sampled_return_cone_sat import cone, forward
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim


def run_axis(axis, n):
    q = 0
    for digit in bin(n)[2:]:
        q = axis[q][int(digit)]
    return q


def profile_values(profile, t):
    axis, g, h = profile['axis'], profile['g'], profile['h']
    return g[run_axis(axis, t)], h[t % 2][run_axis(axis, t//2)]


def successor_pairs(axis):
    # Every n has a padded representation w0 1^j; n+1 is w1 0^j.
    # Every state reached by w is represented by its least BFS witness.
    reached = {0: 0}
    queue = [0]
    for q in queue:
        for digit in (0, 1):
            target = axis[q][digit]
            if target not in reached:
                reached[target] = 2*reached[q]+digit
                queue.append(target)
    assert len(reached) == len(axis)
    pairs = {}
    for q in range(len(axis)):
        pair = axis[q][0], axis[q][1]
        n = 2*reached[q]
        while pair not in pairs:
            assert (run_axis(axis, n), run_axis(axis, n+1)) == pair
            pairs[pair] = n
            pair = axis[pair[0]][1], axis[pair[1]][0]
            n = 2*n+1
    return [dict(states=list(pair), witness=n) for pair, n in sorted(pairs.items())]


def classify_profiles():
    counts = Counter()
    survivors = []
    axes = []
    for record in catalog():
        axis, R = record['delta'], record['states']
        pairs = [item['states'] for item in record['endpoint_pairs']]
        tail = {a for a, b in pairs}
        successors = successor_pairs(axis)
        axes.append(dict(axis=axis, exact_endpoint_relation=record['exact'], successor_pairs=successors))
        for g in itertools.product((0, 1), repeat=R):
            for flat in itertools.product((0, 1), repeat=2*R):
                h = flat[:R], flat[R:]
                counts['all_profiles'] += 1
                if any(g[a] != g[b] for a, b in pairs):
                    continue
                counts['centre_eventually_periodic'] += 1
                if not any(g[a] for a in tail):
                    continue
                counts['centre_eventually_periodic_nonzero'] += 1
                witness = next(((p, i) for p in (0, 1) for i, (a, b) in enumerate(pairs)
                                if not g[axis[a][p]] and h[p][a] != h[p][b]), None)
                if witness is None:
                    continue
                counts['aperiodic_mask'] += 1
                if any(h[0][a] and h[1][a] != 1-g[axis[a][0]] for a in range(R)):
                    continue
                counts['even_time_OR_pin'] += 1
                if any(h[1][a] and h[0][b] != 1-g[axis[a][1]]
                       for a, b in (item['states'] for item in successors)):
                    continue
                counts['all_time_OR_pin'] += 1
                profile = dict(axis=axis, g=list(g), h=[list(row) for row in h])
                p, index = witness
                item = record['exact']['pairs'][index]
                times = [2*item['n']+p, 2*item['shifted']+p]
                observed = [profile_values(profile, t) for t in times]
                assert observed[0][0] == observed[1][0] == 0
                assert observed[0][1] != observed[1][1]
                profile['exact_mask_witness'] = dict(times=times, values=observed)
                survivors.append(profile)
    assert counts == dict(all_profiles=23304, centre_eventually_periodic=9544,
                          centre_eventually_periodic_nonzero=5684, aperiodic_mask=64,
                          even_time_OR_pin=24, all_time_OR_pin=8)
    return dict(counts=dict(counts), axes=axes, surviving_profiles=survivors)


def formula(drive, word, rule=30):
    width, variables, clauses, samples = cone(drive, 1, len(word), rule)
    clauses += [[v if bit == '1' else -v] for v, bit in zip(samples, word)]
    return width, variables, clauses


def solve(drive, word, rule=30):
    width, variables, clauses = formula(drive, word, rule)
    with Glucose3(bootstrap_with=clauses) as solver:
        sat = solver.solve()
        initial = None
        if sat:
            values = set(solver.get_model())
            initial = ''.join(str(int(v in values)) for v in range(1, width+1))
            assert forward(initial, drive, 1, len(word), rule) == word
    return sat, initial


def certify(profile, index):
    axis, g = profile['axis'], profile['g']
    assert axis == [[0, 1], [0, 2], [0, 1]]
    drive = ''.join(map(str, g[:2]))
    assert drive in ('01', '10')
    assert all(g[axis[q][p]] == int(drive[p]) for q in range(3) for p in (0, 1))
    word = ''.join(str(profile_values(profile, t)[1]) for t in range(64))
    assert not solve(drive, word)[0]
    low, high = 1, 64
    while high-low > 1:
        middle = (low+high)//2
        if solve(drive, word[:middle])[0]:
            low = middle
        else:
            high = middle
    prefix = word[:high]
    sat, previous = solve(drive, prefix[:-1])
    assert sat
    width, variables, clauses = formula(drive, prefix)
    with Glucose3(bootstrap_with=clauses, with_proof=True) as solver:
        assert solver.solve() is False
        proof = solver.get_proof()
    directory = HERE/'clockfree-axis3-certificates'
    directory.mkdir(exist_ok=True)
    cnf, drup, log = [directory/f'profile-{index}.{suffix}' for suffix in ('cnf', 'drup', 'log')]
    cnf.write_text(f'p cnf {variables} {len(clauses)}\n'+''.join(
        ' '.join(map(str, row))+' 0\n' for row in clauses))
    drup.write_text('\n'.join(proof)+'\n')
    checked = subprocess.run([drat_trim(), str(cnf), str(drup)],
                             capture_output=True, text=True, timeout=60)
    log.write_text(checked.stdout+checked.stderr)
    assert checked.returncode == 0 and 's VERIFIED' in checked.stdout
    control_sat, control = solve(drive, prefix, 90)
    assert control_sat
    return dict(profile=index, drive=drive, shortest_infeasible_prefix_length=high,
                forbidden_right_trace=prefix, initial_cells=width, variables=variables,
                clauses=len(clauses), SAT_predecessor_initial_right_row=previous,
                SAT_predecessor_forward_verified=True, rule90_initial_right_row=control,
                rule90_forward_verified=True, DRUP_verified=True,
                proof_files={str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in (cnf, drup, log)})


def main():
    result = classify_profiles()
    result['certificates'] = [certify(profile, i) for i, profile in enumerate(result['surviving_profiles'])]
    assert [r['shortest_infeasible_prefix_length'] for r in result['certificates']] == [4,15,8,30,16,31,9,5]
    sys.path.insert(0, str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    result['unchanged_rule90_control'] = rule90_control(6)
    result['evidence'] = 'U visible-profile reduction plus C complete finite classification and eight cones'
    result['scope'] = ('Excludes every clock-free paired-digit coordinate automaton with at most three '
                       'reachable time-axis states, for every finite off-axis state count; not R1.')
    destination = HERE/'clockfree-axis3-profiles.json'
    destination.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(counts=result['counts'],
                         shortest_prefixes=[r['shortest_infeasible_prefix_length'] for r in result['certificates']],
                         all_DRUP_verified=True, rule90_controls_pass=True, scope=result['scope']), indent=2))


if __name__ == '__main__':
    main()
