"""Independently check the registered ancestry-word exclusion by RUP."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from first_fresh_key import RUPChecker, check_proof
from surplus_ancestry_word import DEBTS, INPUT_WIDTH, ROW_WIDTH
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
PROOF = HERE / "surplus-ancestry-word-proof.drat"
CERTIFICATE = HERE / "surplus-ancestry-word-certificate.json"


def numbered_formula() -> tuple[int, list[tuple[int, ...]]]:
    variables = INPUT_WIDTH
    row = list(range(1, INPUT_WIDTH + 1))
    clauses = []
    for time in range(17):
        if time % 4 == 0:
            debt = DEBTS[time // 4]
            relays = sum(2 << (7 * j) for j in range(debt))
            for j in range(7 * debt):
                clauses.append((row[j] if relays >> j & 1 else -row[j],))
            core = row[7 * debt:]
            clauses.append((-core[0],))
            clauses.append((core[1],))
            clauses.append(tuple(-core[j] if 2 >> j & 1 else core[j]
                                 for j in range(7)))
            for cap in sorted(cap_states()):
                clauses.append(tuple(-core[j] if cap >> j & 1 else core[j]
                                     for j in range(14)))
        if time == 16:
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
    assert len(row) == ROW_WIDTH
    return variables, clauses


def renamed(order: list[int]) -> tuple[int, list[tuple[int, ...]]]:
    variables, clauses = numbered_formula()
    assert sorted(order) == list(range(1, variables + 1))
    return variables, [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in clause)
                       for clause in clauses]


def complete_rup(variables: int, clauses: list[tuple[int, ...]]) -> None:
    lines = PROOF.read_text().splitlines()
    assert lines[-1] == "0"
    checker = RUPChecker(variables, clauses)
    for line in lines[:-1]:
        fields = line.split()
        if not fields or fields[0] in ("i", "d"):
            continue
        clause = tuple(map(int, fields[:-1]))
        assert checker.proves(clause), "nonempty producer clause is not RUP"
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
        assert changed, "empty clause lacks a checked RUP completion"
    PROOF.write_text("\n".join(lines[:-1] + additions + ["0"]) + "\n")


def produce() -> dict:
    variables, clauses = numbered_formula()
    order = list(range(1, variables + 1))
    if RUPChecker(variables, clauses).proves(()):
        PROOF.write_text("0\n")
    else:
        import z3

        with TemporaryDirectory(prefix="rule30-surplus-word-") as directory:
            source = Path(directory) / "formula.cnf"
            with source.open("w") as stream:
                stream.write(f"p cnf {variables} {len(clauses)}\n")
                for clause in clauses:
                    stream.write(" ".join(map(str, clause)) + " 0\n")
            solver = z3.Tactic("sat").solver()
            solver.set(**{"drat.file": str(PROOF), "drat.binary": False,
                          "elim_vars": False, "bce": False, "abce": False,
                          "cce": False, "acce": False, "probing": False,
                          "asymm_branch": False})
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
            assert decision == z3.unsat, "registered word exclusion failed"
            del solver
            order = [mapping[j] for j in range(1, variables + 1)]
    variables, clauses = renamed(order)
    complete_rup(variables, clauses)
    additions = check_proof(variables, clauses, PROOF)
    report = {"substance": "certified finite computation", "input_cells": INPUT_WIDTH,
              "full_final_width": ROW_WIDTH, "microsteps": 16,
              "variables": variables, "clauses": len(clauses),
              "literal_map": order, "checked_RUP_additions": additions,
              "proof_sha256": hashlib.sha256(PROOF.read_bytes()).hexdigest(),
              "scope": "no X-free 0,0,+1,+1 prefix ends at normalized head01"}
    CERTIFICATE.write_text(json.dumps(report, indent=2) + "\n")
    return report


def verify() -> dict:
    saved = json.loads(CERTIFICATE.read_text())
    assert hashlib.sha256(PROOF.read_bytes()).hexdigest() == saved["proof_sha256"]
    variables, clauses = renamed(saved["literal_map"])
    additions = check_proof(variables, clauses, PROOF)
    assert variables == saved["variables"] and len(clauses) == saved["clauses"]
    assert additions == saved["checked_RUP_additions"]
    return {key: saved[key] for key in ("variables", "clauses", "checked_RUP_additions")}


if __name__ == "__main__":
    report = produce() if sys.argv[1:] == ["--produce"] else verify()
    print(json.dumps({key: value for key, value in report.items() if key != "literal_map"}))
