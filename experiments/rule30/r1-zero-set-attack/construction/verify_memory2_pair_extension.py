"""Independent exhaustive finite-lift and refinement semantics replay.

For each stored counterexample and EACH possible right-bit word, simplify
the actual CNF cut with its source path enabled.  Its residual is checked
against the exact frozen-FWD equations and required target graph edges.
This verifies cut meaning for every graph assignment, not only the graph
which originally generated the counterexample.  Graph inclusion is also
rechecked using explicit sets of right-bit pairs instead of bit masks.
"""
from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import subprocess

from memory2_pair_extension import HERE, FWD, build, add_counterexample
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim


def independent_inclusion(active, rule):
    vertices = {(p, a, b) for p, a, b, c in active}
    assert all((1-p, b, c) in vertices for p, a, b, c in active)
    states = {(p, a, b, frozenset(itertools.product((0, 1), repeat=2)))
              for p, a, b in vertices}
    queue = deque(states)
    while queue:
        p, a, b, pairs = queue.popleft()
        for c in range(4):
            if (p, a, b, c) not in active:
                continue
            next_pairs = set()
            for x, y in pairs:
                if FWD[rule](a // 2, a % 2, x) != b % 2:
                    continue
                if FWD[rule](b // 2, b % 2, y) != c % 2:
                    continue
                for z in (0, 1):
                    if (p, 2*(a % 2)+x, 2*(b % 2)+y, 2*(c % 2)+z) in active:
                        next_pairs.add((y, z))
            if not next_pairs:
                return False, len(states)
            state = (1-p, b, c, frozenset(next_pairs))
            if state not in states:
                states.add(state)
                queue.append(state)
    return True, len(states)


def verify_run(length):
    report = json.loads((HERE / f'memory2-pair-rule30-B{length}.json').read_text())
    formula, edge_ids, _ = build(length)
    assignment_count = 0
    checked_cuts = 0
    for number, cut in enumerate(report['counterexamples']):
        active = set(map(tuple, cut['candidate_edges']))
        assert not independent_inclusion(active, 30)[0]
        path, phase = cut['source_path'], cut['start_phase']
        source = {( (phase+i) % 2, *path[i:i+3]) for i in range(len(path)-2)}
        assert source <= active
        added = add_counterexample(formula, edge_ids, cut, number)
        source_ids = {edge_ids[key] for key in source}
        any_lift = False
        for right in itertools.product((0, 1), repeat=len(path)):
            assignment_count += 1
            assigned = {identifier: True for identifier in source_ids}
            assigned.update({formula.variables['lift', number, i]: bool(bit)
                             for i, bit in enumerate(right)})
            actual_false = False
            actual_units = set()
            for clause in added:
                if any(abs(v) in assigned and assigned[abs(v)] == (v > 0) for v in clause):
                    continue
                residual = {v for v in clause if abs(v) not in assigned}
                if not residual:
                    actual_false = True
                else:
                    assert len(residual) == 1
                    actual_units.update(residual)
            expected_false = any(FWD[30](path[i] // 2, path[i] % 2, right[i]) != path[i+1] % 2
                                 for i in range(len(path)-1))
            expected_units = set()
            target_keys = []
            for i in range(len(path)-2):
                target = ((phase+i) % 2, *(2*(path[i+j] % 2)+right[i+j] for j in range(3)))
                target_keys.append(target)
                if target not in edge_ids:
                    expected_false = True
                elif edge_ids[target] not in source_ids:
                    expected_units.add(edge_ids[target])
            assert actual_false == expected_false
            if not expected_false:
                assert actual_units == expected_units
                any_lift |= all(key in active for key in target_keys)
        assert not any_lift
        checked_cuts += 1
    assert len(formula.variables) == report['variables']
    assert len(formula.clauses) == report['clauses']
    cnf_text = f'p cnf {len(formula.variables)} {len(formula.clauses)}\n'+''.join(
        ' '.join(map(str, clause))+' 0\n' for clause in sorted(formula.clauses))
    for relative, digest in report['proof_files'].items():
        path = HERE / relative
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        if path.suffix == '.cnf':
            assert path.read_text() == cnf_text
            cnf_path = path
        elif path.suffix == '.drup':
            drup_path = path
    check = subprocess.run([drat_trim(), str(cnf_path), str(drup_path)],
                           capture_output=True, text=True, timeout=60)
    assert check.returncode == 0 and 's VERIFIED' in check.stdout
    return dict(cycle_length=length, checked_cuts=checked_cuts,
                all_right_word_assignments_checked=assignment_count,
                all_graph_assignments_covered_symbolically_by_residual_units=True,
                proof_reconstructed_and_verified=True)


if __name__ == '__main__':
    results = [verify_run(length) for length in (6, 10)]
    _, edge_ids, _ = build(6, rule=90)
    control, states = independent_inclusion(set(edge_ids), 90)
    assert control
    report = dict(evidence='C', results=results,
                  independent_rule90=dict(surjective=control, subset_states=states),
                  scope='Only memory-two phase-two graphs with the stated paired cycle lengths are excluded.')
    (HERE / 'memory2-pair-independent-replay.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
