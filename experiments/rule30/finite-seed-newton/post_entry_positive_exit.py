"""Exclude both positive exits by their exact physical two-relay prefix."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from first_fresh_key import RUPChecker, check_proof
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
DEBTS = (0, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1)
INPUT_WIDTH = 61
PROOF = HERE / "post-entry-positive-exit-proof.drat"
CERTIFICATE = HERE / "post-entry-positive-exit-certificate.json"


def cap_absorption() -> dict:
    from defect_rank import assemble, normalize
    from verify import numbered_rows

    outcomes = []
    for cap in sorted(cap_states()):
        for tail in range(16):
            source = assemble(1, cap | (tail << 14))
            row = list(numbered_rows(source, 4, DRIVE))[-1]
            layers, child = normalize(sum(bit << j for j, bit in enumerate(row)))
            assert layers == 1 and child & 16383 in cap_states()
            outcomes.append([cap, tail, child & 16383])
    assert len(outcomes) == 240
    return {"input_core_cells": 18, "complete_cones": 240, "outcomes": outcomes}


def numbered_formula() -> tuple[int, list[tuple[int, ...]]]:
    variables = INPUT_WIDTH
    row = list(range(1, INPUT_WIDTH + 1))
    clauses = []
    for time in range(45):
        if time == 44:
            for j in range(14):
                clauses.append((row[j] if 258 >> j & 1 else -row[j],))
            break
        if time % 4 == 0:
            debt = DEBTS[time // 4]
            if debt:
                for j in range(7):
                    clauses.append((row[j] if 2 >> j & 1 else -row[j],))
            core = row[7 * debt:]
            clauses.append(tuple(-core[j] if 2 >> j & 1 else core[j]
                                 for j in range(7)))
            for cap in sorted(cap_states()):
                clauses.append(tuple(-core[j] if cap >> j & 1 else core[j]
                                     for j in range(14)))
            clauses.extend(((-row[0],), (row[1],)))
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
    assert len(row) == 105
    return variables, clauses


def produce() -> dict:
    variables, clauses = numbered_formula()
    if RUPChecker(variables, clauses).proves(()):
        PROOF.write_text("0\n")
        order = list(range(1, variables + 1))
    else:
        import z3

        with TemporaryDirectory(prefix="rule30-positive-exit-") as directory:
            source = Path(directory) / "formula.cnf"
            with source.open("w") as stream:
                stream.write(f"p cnf {variables} {len(clauses)}\n")
                for clause in clauses:
                    stream.write(" ".join(map(str, clause)) + " 0\n")
            solver = z3.Tactic("sat").solver()
            solver.set(**{"drat.file": str(PROOF), "drat.binary": False,
                          "elim_vars": False, "scc": False, "bce": False,
                          "abce": False, "cce": False, "probing": False})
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
            print(f"numbered positive-exit prefix: {decision}", flush=True)
            if decision != z3.unsat:
                raise AssertionError("numbered formula did not exclude the positive exit")
            del solver
        order = [mapping[j] for j in range(1, variables + 1)]
        renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
        lines = [line[2:] if line.startswith("i ") else line
                 for line in PROOF.read_text().splitlines()]
        assert lines[-1] == "0"
        checker = RUPChecker(variables, renamed)
        for index, line in enumerate(lines[:-1], 1):
            fields = line.split()
            if fields[0] == "d":
                continue
            clause = tuple(map(int, fields[:-1]))
            assert checker.proves(clause), f"unchecked producer clause at line {index}"
            checker.add(clause)
        additions = []
        while not checker.proves(()):
            changed = False
            fixed = set(checker.units)
            for variable in range(1, variables + 1):
                if variable in fixed or -variable in fixed:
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
                raise AssertionError("missing checked final contradiction")
        PROOF.write_text("\n".join(lines[:-1] + additions + ["0"]) + "\n")
    renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
    checked = check_proof(variables, renamed, PROOF)
    report = {"substance": "certified finite computation", "debts": list(DEBTS),
              "input_width": INPUT_WIDTH, "full_final_width": 105, "microsteps": 44,
              "final_prefix": 258, "final_prefix_width": 14,
              "variables": variables, "clauses": len(clauses),
              "checked_RUP_additions": checked, "literal_map": order,
              "cap_absorption": cap_absorption(),
              "proof_sha256": hashlib.sha256(PROOF.read_bytes()).hexdigest()}
    CERTIFICATE.write_text(json.dumps(report, indent=2) + "\n")
    return report


def verify() -> dict:
    saved = json.loads(CERTIFICATE.read_text())
    assert saved["debts"] == list(DEBTS)
    assert saved["proof_sha256"] == hashlib.sha256(PROOF.read_bytes()).hexdigest()
    assert (saved["input_width"], saved["full_final_width"], saved["microsteps"]) == (61, 105, 44)
    assert (saved["final_prefix"], saved["final_prefix_width"]) == (258, 14)
    assert saved["cap_absorption"] == cap_absorption()
    variables, clauses = numbered_formula()
    order = saved["literal_map"]
    assert sorted(order) == list(range(1, variables + 1))
    renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
    checked = check_proof(variables, renamed, PROOF)
    assert (variables, len(clauses), checked) == (
        saved["variables"], saved["clauses"], saved["checked_RUP_additions"])
    return {key: saved[key] for key in ("variables", "clauses", "checked_RUP_additions")}


if __name__ == "__main__":
    report = produce() if sys.argv[1:] == ["--produce"] else verify()
    print(json.dumps({key: value for key, value in report.items() if key != "literal_map"}))
