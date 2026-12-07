"""Independent CNF model, Glucose controls and occurrence-count RUP replay.

Only pulse lengths 1 and 8 are independently re-solved/replayed here.
The package's main certificate checker covers every pulse length 1..8.
"""

from collections import defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent


def encode(pulse, rule=30, target=(1, 0, 1, 0, 1)):
    clock = (0,) * 22 + (1,) * pulse + (0,) * 22
    width = len(clock) + 5

    def cell(t, i):
        return 1 + t * width - t * (t - 1) // 2 + i

    clauses = []
    for t, boundary in enumerate(clock):
        for i in range(width - t - 1):
            for left, middle, right, out in product((0, 1), repeat=4):
                if out == ((rule >> (4 * left + 2 * middle + right)) & 1):
                    continue
                if i == 0:
                    if left != boundary:
                        continue
                    variables = (cell(t, i), cell(t, i + 1), cell(t + 1, i))
                    values = (middle, right, out)
                else:
                    variables = (cell(t, i - 1), cell(t, i), cell(t, i + 1), cell(t + 1, i))
                    values = (left, middle, right, out)
                clauses.append([v if b == 0 else -v for v, b in zip(variables, values)])
    clauses.append([cell(len(clock), i) * (1 if bit == 0 else -1)
                    for i, bit in enumerate(target)])
    return clauses, cell(len(clock), 4), width, clock


def scalar_replay(initial, clock, rule):
    row = list(initial)
    for boundary in clock:
        row = [(rule >> (4 * (boundary if i == 0 else row[i - 1])
                         + 2 * row[i] + row[i + 1])) & 1
               for i in range(len(row) - 1)]
    return row


class OccurrenceRUP:
    """Unit propagation by occurrence counts, with no moving watches.

    Deletions can be ignored soundly: every retained added clause has
    already been proved implied by the original formula. This is a
    distinct propagation implementation from verify_entry.py.
    """

    def __init__(self, clauses, variables):
        self.clauses = []
        self.occurrences = defaultdict(list)
        self.units = []
        self.variables = variables
        self.has_empty = False
        for clause in clauses:
            self.add(clause)

    def add(self, clause):
        clause = tuple(dict.fromkeys(clause))
        index = len(self.clauses)
        self.clauses.append(clause)
        for literal in clause:
            self.occurrences[literal].append(index)
        if len(clause) == 1:
            self.units.append(clause[0])
        elif not clause:
            self.has_empty = True

    def implies_by_rup(self, clause):
        if self.has_empty:
            return True
        values = [0] * (self.variables + 1)
        remaining = [len(c) for c in self.clauses]
        satisfied = bytearray(len(self.clauses))
        queue = [-literal for literal in clause] + self.units
        head = 0
        while head < len(queue):
            literal = queue[head]
            head += 1
            variable = abs(literal)
            value = 1 if literal > 0 else -1
            if values[variable]:
                if values[variable] != value:
                    return True
                continue
            values[variable] = value
            for index in self.occurrences[literal]:
                satisfied[index] = 1
            for index in self.occurrences[-literal]:
                if satisfied[index]:
                    continue
                remaining[index] -= 1
                if remaining[index] == 0:
                    return True
                if remaining[index] == 1:
                    undecided = [x for x in self.clauses[index] if values[abs(x)] == 0]
                    assert len(undecided) == 1
                    queue.append(undecided[0])
        return False


def replay_certificate(clauses, variables, proof):
    engine = OccurrenceRUP(clauses, variables)
    added = deleted = 0
    empty_checked = False
    for line_number, line in enumerate(proof.read_text().splitlines(), 1):
        fields = line.split()
        if not fields:
            continue
        if fields[0] == 'd':
            assert fields[-1] == '0'
            deleted += 1
            continue
        assert fields[-1] == '0'
        clause = [int(x) for x in fields[:-1]]
        assert all(0 < abs(x) <= variables for x in clause)
        assert engine.implies_by_rup(clause), (proof.name, line_number, clause)
        engine.add(clause)
        added += 1
        if not clause:
            empty_checked = True
    assert empty_checked
    return {'added_RUP_clauses': added, 'soundly_ignored_deletions': deleted,
            'empty_clause_checked': empty_checked,
            'proof_sha256': sha256(proof.read_bytes()).hexdigest()}


def main():
    results = []
    for pulse in (1, 8):
        clauses, variables, width, clock = encode(pulse)
        with Solver(name='glucose4', bootstrap_with=clauses) as solver:
            satisfiable = solver.solve()
            assert not satisfiable
        proof = HERE / 'certificates' / f'entry_L{pulse}.rup'
        replay = replay_certificate(clauses, variables, proof)
        canonical = sorted(tuple(sorted(c)) for c in clauses)
        results.append({'pulse': pulse, 'satisfiable': satisfiable,
                        'variables': variables, 'clauses': len(clauses),
                        'complete_initial_cone_width': width,
                        'canonical_clause_sha256': sha256(repr(canonical).encode()).hexdigest(),
                        'independent_RUP_replay': replay})

    controls = []
    for name, rule, target in [('wrong_target', 30, (1, 0, 1, 0, 0)),
                               ('rule90', 90, (1, 0, 1, 0, 1))]:
        clauses, _, width, clock = encode(1, rule=rule, target=target)
        with Solver(name='glucose4', bootstrap_with=clauses) as solver:
            assert solver.solve()
            model = set(solver.get_model())
            initial = [int(i + 1 in model) for i in range(width)]
        final = scalar_replay(initial, clock, rule)
        assert final != list(target)
        if rule == 30:
            assert final == [1, 0, 1, 0, 1]
        controls.append({'name': name, 'rule': rule, 'satisfiable': True,
                         'finite_initial_row': ''.join(map(str, initial)),
                         'occupied_positive_sites': [i + 1 for i, bit in enumerate(initial) if bit],
                         'zero_right_tail': True,
                         'scalar_final_prefix': ''.join(map(str, final)),
                         'forbidden_target': ''.join(map(str, target))})

    # Test the independent proof-checking mechanism itself without a solver.
    tiny = OccurrenceRUP([[1, 2]], 2)
    assert not tiny.implies_by_rup([])
    assert not tiny.implies_by_rup([1])
    assert tiny.implies_by_rup([1, 2])
    unsat_tiny = OccurrenceRUP([[1, 2], [-1], [-2]], 2)
    assert unsat_tiny.implies_by_rup([])
    result = {'status': 'pass', 'independent_cases': results,
              'SAT_controls_with_direct_scalar_replay': controls,
              'RUP_mechanism_controls': 4,
              'scope': 'Independent model and second proof replay for L1/L8 only; main verifier covers all eight certificates.',
              'checker_sha256': sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE / 'independent_controls.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': 'pass', 'independent_pulses': [1, 8],
                      'RUP_additions': [r['independent_RUP_replay']['added_RUP_clauses'] for r in results],
                      'SAT_controls': len(controls)}))


if __name__ == '__main__':
    main()
