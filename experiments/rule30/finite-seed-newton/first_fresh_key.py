"""Check the first new five-bit key in the registered return prefix."""

from __future__ import annotations

from collections import defaultdict, deque
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from zero_suffix import DRIVE


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "first-fresh-key-certificate.json"
PROOF = HERE / "first-fresh-key-proof.drat"
DEBTS = (0, 1, 2, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0)


def numbered_formula() -> tuple[int, list[tuple[int, ...]]]:
    variables = 62
    row = list(range(1, 63))
    clauses = []
    earlier = []
    for time in range(49):
        if time % 4 == 0:
            block = time // 4
            debt = DEBTS[block]
            if debt:
                relays = sum(2 << (7 * j) for j in range(debt))
                for j in range(7 * debt):
                    clauses.append((row[j] if relays >> j & 1 else -row[j],))
            clauses.append(tuple(-row[7 * debt + j] if 2 >> j & 1 else row[7 * debt + j]
                                 for j in range(7)))
            if debt == 1:
                earlier.append(tuple(row[7:12]))
            prefix = 15754 if block == 0 else (7138, 14922, 13858, 3210)[block - 9] if block >= 9 else None
            if prefix is not None:
                for j in range(14):
                    clauses.append((row[j] if prefix >> j & 1 else -row[j],))
        if time == 48:
            break
        successor = []
        for position in range(len(row) + 1):
            inputs = (bool(DRIVE[time % 4]) if position == 0 else row[position - 1],
                      row[position] if position < len(row) else False,
                      row[position + 1] if position + 1 < len(row) else False)
            variables += 1
            successor.append(variables)
            for assignment in range(8):
                bits = (assignment >> 2, assignment >> 1 & 1, assignment & 1)
                clause = []
                for variable, bit in zip(inputs, bits):
                    if type(variable) is bool:
                        if variable != bool(bit):
                            break
                    else:
                        clause.append(-variable if bit else variable)
                else:
                    clause.append(variables if 30 >> assignment & 1 else -variables)
                    clauses.append(tuple(clause))
        row = successor
    assert len(row) == 110 and len(earlier) == 7
    selectors = []
    for bits in earlier:
        variables += 1
        selectors.append(variables)
        for j, variable in enumerate(bits):
            clauses.append((-variables, variable if 26 >> j & 1 else -variable))
    clauses.append(tuple(selectors))
    return variables, clauses


class RUPChecker:
    def __init__(self, variables: int, clauses: list[tuple[int, ...]]) -> None:
        self.variables = variables
        self.clauses: list[list[int]] = []
        self.watches: dict[int, list[int]] = defaultdict(list)
        self.units: list[int] = []
        self.empty = False
        for clause in clauses:
            self.add(clause)

    def add(self, clause: tuple[int, ...]) -> None:
        assert all(0 < abs(literal) <= self.variables for literal in clause)
        current = list(dict.fromkeys(clause))
        if not current:
            self.empty = True
        elif len(current) == 1:
            self.units.append(current[0])
        else:
            index = len(self.clauses)
            self.clauses.append(current)
            self.watches[current[0]].append(index)
            self.watches[current[1]].append(index)

    def proves(self, clause: tuple[int, ...]) -> bool:
        if self.empty:
            return True
        values = bytearray(self.variables + 1)
        queue: deque[int] = deque()

        def assign(literal: int) -> bool:
            variable = abs(literal)
            expected = 1 if literal > 0 else 2
            if values[variable]:
                return values[variable] == expected
            values[variable] = expected
            queue.append(literal)
            return True

        def value(literal: int) -> int:
            state = values[abs(literal)]
            return 0 if not state else 1 if state == (1 if literal > 0 else 2) else -1

        for literal in self.units:
            if not assign(literal):
                return True
        for literal in clause:
            if not assign(-literal):
                return True
        while queue:
            false_literal = -queue.popleft()
            watching = self.watches[false_literal]
            position = 0
            while position < len(watching):
                current = self.clauses[watching[position]]
                if current[0] == false_literal:
                    current[0], current[1] = current[1], current[0]
                assert current[1] == false_literal
                if value(current[0]) == 1:
                    position += 1
                    continue
                replacement = next((j for j in range(2, len(current)) if value(current[j]) != -1), None)
                if replacement is not None:
                    current[1], current[replacement] = current[replacement], current[1]
                    self.watches[current[1]].append(watching[position])
                    watching[position] = watching[-1]
                    watching.pop()
                    continue
                if not assign(current[0]):
                    return True
                position += 1
        return False


def check_proof(variables: int, clauses: list[tuple[int, ...]], proof: Path) -> int:
    checker = RUPChecker(variables, clauses)
    additions = 0
    with proof.open() as stream:
        for line in stream:
            fields = line.split()
            if not fields or fields[0] in ("i", "d"):
                continue
            assert fields[-1] == "0", "unterminated clause"
            clause = tuple(map(int, fields[:-1]))
            assert all(0 < abs(literal) <= variables for literal in clause)
            if not checker.proves(clause):
                raise AssertionError(f"proof addition {additions + 1} is not RUP")
            additions += 1
            if not clause:
                return additions
            checker.add(clause)
    raise AssertionError("missing checked empty clause")


def renamed_formula(order: list[int]) -> tuple[int, list[tuple[int, ...]]]:
    variables, clauses = numbered_formula()
    assert sorted(order) == list(range(1, variables + 1)), "literal map is not bijective"
    return variables, [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in clause)
                       for clause in clauses]


def produce() -> dict:
    import z3

    variables, clauses = numbered_formula()
    with TemporaryDirectory(prefix="rule30-fresh-key-") as directory:
        source = Path(directory) / "formula.cnf"
        with source.open("w") as stream:
            stream.write(f"p cnf {variables} {len(clauses)}\n")
            for clause in clauses:
                stream.write(" ".join(map(str, clause)) + " 0\n")
        solver = z3.Tactic("sat").solver()
        solver.set(**{"drat.file": str(PROOF), "drat.binary": False})
        solver.from_file(str(source))
        mapping = {}
        for line in solver.dimacs().splitlines():
            if not line or line[0] in "cp":
                continue
            for literal in map(int, line.split()[:-1]):
                if abs(literal) not in mapping:
                    mapping[abs(literal)] = len(mapping) + 1
        for variable in range(1, variables + 1):
            if variable not in mapping:
                mapping[variable] = len(mapping) + 1
        decision = solver.check()
        print(f"first-fresh-key {decision}", flush=True)
        if decision != z3.unsat:
            raise AssertionError("registered exclusion was not refuted")
        del solver
    order = [mapping[j] for j in range(1, variables + 1)]
    variables, renamed = renamed_formula(order)
    checked = check_proof(variables, renamed, PROOF)
    report = {"substance": "certified finite computation", "input_width": 62,
              "full_final_width": 110, "microsteps": 48, "variables": variables,
              "clauses": len(clauses), "checked_RUP_additions": checked,
              "literal_map": order, "proof_sha256": hashlib.sha256(PROOF.read_bytes()).hexdigest(),
              "scope": "the registered prefix through twelve has no earlier debt-one key 26 mod 32"}
    CERTIFICATE.write_text(json.dumps(report, indent=2) + "\n")
    return report


def verify() -> dict:
    saved = json.loads(CERTIFICATE.read_text())
    assert hashlib.sha256(PROOF.read_bytes()).hexdigest() == saved["proof_sha256"]
    variables, clauses = renamed_formula(saved["literal_map"])
    checked = check_proof(variables, clauses, PROOF)
    assert checked == saved["checked_RUP_additions"]
    return {"variables": variables, "clauses": len(clauses), "checked_RUP_additions": checked}


if __name__ == "__main__":
    report = produce() if sys.argv[1:] == ["--produce"] else verify()
    print(json.dumps({k: v for k, v in report.items() if k != "literal_map"}), flush=True)
