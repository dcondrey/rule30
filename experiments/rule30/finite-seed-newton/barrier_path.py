"""Certify shared-tail incompatibility of the registered 22-cell route."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from first_fresh_key import RUPChecker, check_proof
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
PATH = HERE / "post-consumption-barrier-path-22.json"
PROOF = HERE / "barrier-path-proof.drat"
CERTIFICATE = HERE / "barrier-path-certificate.json"
INPUT_WIDTH = 68
BLOCKS = 10


def local_edges() -> dict:
    from defect_rank import assemble, core_step, normalize
    from verify import numbered_rows

    path = json.loads(PATH.read_text())
    states = path["path"]
    mask = (1 << 22) - 1
    witnesses = []

    def checked_step(parent: int) -> tuple[int, int]:
        change, child = core_step(parent)
        row = list(numbered_rows(assemble(1, parent), 4, DRIVE))[-1]
        packed = sum(bit << j for j, bit in enumerate(row))
        assert normalize(packed) == (change + 1, child)
        assert parent & 16383 not in cap_states() and child & 16383 not in cap_states()
        return change, child

    layers, root = normalize(path["root_source"])
    assert layers == 1
    change, child = checked_step(root)
    assert change == -1 and child & mask == states[0][1]
    for index, ((debt, prefix), (next_debt, next_prefix)) in enumerate(zip(states, states[1:])):
        expected = next_debt - debt
        extra = max(0, 4 + 7 * expected)
        candidates = []
        for tail in range(1 << extra):
            parent = prefix | (tail << 22)
            actual, child = core_step(parent)
            if actual == expected and child & mask == next_prefix:
                candidates.append(parent)
        assert candidates, f"no individual edge at {index}"
        parent = min(candidates)
        actual, child = checked_step(parent)
        assert actual == expected and child & mask == next_prefix
        witnesses.append({"source_index": index, "delta": expected,
                          "parent": parent, "child": child})
    final = []
    for tail in range(8):
        parent = states[-1][1] | (tail << 22)
        change, child = core_step(parent)
        if change == 1 and child & 16383 not in cap_states():
            final.append(parent)
    assert final, "final restoration always enters X"
    parent = min(final)
    change, child = checked_step(parent)
    return {"entering_raw_source": path["root_source"],
            "individual_edges": witnesses,
            "final_restoration": {"parent": parent, "child": child, "delta": change}}


def numbered_formula() -> tuple[int, list[tuple[int, ...]]]:
    path = json.loads(PATH.read_text())
    assert path["width"] == 22 and len(path["path"]) == 9
    debts = (1, *(d for d, _ in path["path"]), 2)
    variables = INPUT_WIDTH
    row = list(range(1, INPUT_WIDTH + 1))
    clauses = []
    for time in range(4 * BLOCKS + 1):
        if time % 4 == 0:
            block = time // 4
            debt = debts[block]
            relay_word = sum(2 << (7 * j) for j in range(debt))
            for j in range(7 * debt):
                clauses.append((row[j] if relay_word >> j & 1 else -row[j],))
            core = row[7 * debt:]
            clauses.append(tuple(-core[j] if 2 >> j & 1 else core[j]
                                 for j in range(7)))
            for cap in sorted(cap_states()):
                clauses.append(tuple(-core[j] if cap >> j & 1 else core[j]
                                     for j in range(14)))
            if 1 <= block <= 9:
                prefix = path["path"][block - 1][1]
                for j in range(22):
                    clauses.append((core[j] if prefix >> j & 1 else -core[j],))
        if time == 4 * BLOCKS:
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
    assert len(row) == 108
    return variables, clauses


def produce() -> dict:
    variables, clauses = numbered_formula()
    if RUPChecker(variables, clauses).proves(()):
        PROOF.write_text("0\n")
        order = list(range(1, variables + 1))
    else:
        import z3

        with TemporaryDirectory(prefix="rule30-barrier-path-") as directory:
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
            print(f"registered barrier route: {decision}", flush=True)
            if decision == z3.sat:
                from quiet64_cone import least_witness

                replay_solver = z3.Solver()
                cells = [None, *(z3.Bool(f"route_cell_{j}") for j in range(1, variables + 1))]
                replay_solver.add(*(z3.Or(*(cells[abs(x)] if x > 0 else z3.Not(cells[abs(x)])
                                           for x in clause)) for clause in clauses))
                initial = z3.BitVec("route_initial", INPUT_WIDTH)
                replay_solver.add(*(cells[j + 1] == (z3.Extract(j, j, initial) == 1)
                                    for j in range(INPUT_WIDTH)))
                seed = least_witness(replay_solver, initial)
                (HERE / "barrier-path-witness.json").write_text(json.dumps(
                    {"seed": seed, "substance": "producer SAT; independent replay pending"},
                    indent=2) + "\n")
                raise AssertionError(f"registered route has finite witness {seed}")
            if decision != z3.unsat:
                raise RuntimeError("registered route undecided")
            del solver
        order = [mapping[j] for j in range(1, variables + 1)]
    renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in clause)
               for clause in clauses]
    complete_rup(variables, renamed)
    additions = check_proof(variables, renamed, PROOF)
    report = {"substance": "certified finite computation", "input_width": INPUT_WIDTH,
              "full_final_width": 108, "microsteps": 40, "variables": variables,
              "clauses": len(clauses), "checked_RUP_additions": additions,
              "literal_map": order,
              "proof_sha256": hashlib.sha256(PROOF.read_bytes()).hexdigest(),
              "path_sha256": hashlib.sha256(PATH.read_bytes()).hexdigest(),
              "local_edge_checks": local_edges(),
              "scope": "the registered 22-cell route cannot share one finite initial tail"}
    CERTIFICATE.write_text(json.dumps(report, indent=2) + "\n")
    return report


def complete_rup(variables: int, clauses: list[tuple[int, ...]]) -> None:
    lines = PROOF.read_text().splitlines()
    assert lines[-1] == "0"
    checker = RUPChecker(variables, clauses)
    for line in lines[:-1]:
        fields = line.split()
        if fields[0] in ("i", "d"):
            continue
        clause = tuple(map(int, fields[:-1]))
        assert checker.proves(clause), "unchecked producer clause"
        checker.add(clause)
    additions = []
    while not checker.proves(()):
        changed = False
        existing = set(checker.units)
        for variable in range(1, variables + 1):
            if variable in existing or -variable in existing:
                continue
            for literal in (variable, -variable):
                if checker.proves((literal,)):
                    checker.add((literal,))
                    additions.append(f"{literal} 0")
                    changed = True
                    break
            if checker.proves(()):
                break
        if not changed:
            raise AssertionError("producer empty clause has no checked RUP completion")
    PROOF.write_text("\n".join(lines[:-1] + additions + ["0"]) + "\n")


def verify() -> dict:
    saved = json.loads(CERTIFICATE.read_text())
    assert saved["proof_sha256"] == hashlib.sha256(PROOF.read_bytes()).hexdigest()
    assert saved["path_sha256"] == hashlib.sha256(PATH.read_bytes()).hexdigest()
    assert saved["local_edge_checks"] == local_edges()
    variables, clauses = numbered_formula()
    order = saved["literal_map"]
    assert sorted(order) == list(range(1, variables + 1))
    renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in clause)
               for clause in clauses]
    additions = check_proof(variables, renamed, PROOF)
    assert additions == saved["checked_RUP_additions"]
    assert variables == saved["variables"] and len(clauses) == saved["clauses"]
    return {key: saved[key] for key in ("variables", "clauses", "checked_RUP_additions")}


if __name__ == "__main__":
    report = produce() if sys.argv[1:] == ["--produce"] else verify()
    print(json.dumps({key: value for key, value in report.items() if key != "literal_map"}))
