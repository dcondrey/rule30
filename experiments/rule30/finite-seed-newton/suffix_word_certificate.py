"""Numbered-gate RUP certificates for the registered delayed-unit words."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from first_fresh_key import RUPChecker, check_proof
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "suffix-word-certificates.json"
PREFIX_CERTIFICATE = HERE / "suffix-prefix-certificates.json"


def numbered_formula(zeros: int, continued: bool = False) -> tuple[int, list[tuple[int, ...]]]:
    assert zeros in (0, 1, 2)
    changes = [0, 1] + [0] * zeros + [2, 2]
    debts = [0]
    for change in changes:
        debts.append(debts[-1] + change)
    variables = 73 if continued else 61
    row = list(range(1, variables + 1)) + [False, False, True]
    clauses = []
    microsteps = 4 * len(changes)
    for time in range(microsteps + 1):
        if time % 4 == 0:
            debt = debts[time // 4]
            prefix = sum(2 << (7 * j) for j in range(debt))
            for j in range(7 * debt):
                clauses.append((row[j] if prefix >> j & 1 else -row[j],))
            core = row[7 * debt:]
            if time < microsteps:
                clauses.append(tuple(-core[j] if 2 >> j & 1 else core[j] for j in range(7)))
                clauses.extend(((-row[0],), (row[1],)))
            elif not continued:
                clauses.append((core[0], -core[1]))
            else:
                clauses.append(tuple(-core[j] if 2 >> j & 1 else core[j] for j in range(7)))
                clauses.extend(((-core[0],), (core[1],)))
                for cap in sorted(cap_states()):
                    clauses.append(tuple(-core[j] if cap >> j & 1 else core[j] for j in range(14)))
        if time == microsteps:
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
    assert len(row) == (92 if continued else 80) + 4 * zeros
    return variables, clauses


def complete_proof(path: Path, variables: int, clauses: list[tuple[int, ...]]) -> None:
    lines = [line[2:] if line.startswith("i ") else line for line in path.read_text().splitlines()]
    assert lines[-1] == "0"
    checker = RUPChecker(variables, clauses)
    verified = []
    deferred = []
    for line in lines:
        fields = line.split()
        if fields[0] == "d":
            continue
        clause = tuple(map(int, fields[:-1]))
        assert all(0 < abs(literal) <= variables for literal in clause)
        if checker.proves(clause):
            checker.add(clause)
            if clause:
                verified.append(clause)
        else:
            deferred.append(clause)
    while not checker.proves(()):
        changed = False
        remaining = []
        for clause in deferred:
            if checker.proves(clause):
                checker.add(clause)
                if clause:
                    verified.append(clause)
                changed = True
            else:
                remaining.append(clause)
        deferred = remaining
        if checker.proves(()):
            break
        if changed:
            continue
        fixed = set(checker.units)
        for variable in range(1, variables + 1):
            if variable in fixed or -variable in fixed:
                continue
            for literal in (variable, -variable):
                if checker.proves((literal,)):
                    checker.add((literal,))
                    verified.append((literal,))
                    changed = True
                    break
            if checker.proves(()):
                break
        if not changed:
            raise AssertionError("no checked final contradiction")
    path.write_text("".join(" ".join(map(str, clause)) + " 0\n" for clause in verified) + "0\n")


def produce(continued: bool = False) -> dict:
    records = []
    for zeros in range(3):
        variables, clauses = numbered_formula(zeros, continued)
        kind = "prefix" if continued else "word"
        path = HERE / f"suffix-{kind}-{zeros}-proof.drat"
        if RUPChecker(variables, clauses).proves(()):
            path.write_text("0\n")
            order = list(range(1, variables + 1))
        else:
            import z3

            with TemporaryDirectory(prefix="rule30-suffix-word-") as directory:
                source = Path(directory) / "formula.cnf"
                with source.open("w") as stream:
                    stream.write(f"p cnf {variables} {len(clauses)}\n")
                    for clause in clauses:
                        stream.write(" ".join(map(str, clause)) + " 0\n")
                solver = z3.Tactic("sat").solver()
                solver.set(**{"drat.file": str(path), "drat.binary": False,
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
                status = solver.check()
                print(f"numbered suffix word z={zeros}: {status}", flush=True)
                assert status == z3.unsat
                del solver
            order = [mapping[j] for j in range(1, variables + 1)]
            renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
            complete_proof(path, variables, renamed)
        renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
        checked = check_proof(variables, renamed, path)
        records.append({"zeros": zeros, "variables": variables, "clauses": len(clauses),
                        "checked_RUP_additions": checked, "literal_map": order,
                        "proof_sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        print(f"checked z={zeros}: {checked} additions", flush=True)
    saved = {"substance": "certified finite computation", "cases": records}
    target = PREFIX_CERTIFICATE if continued else CERTIFICATE
    target.write_text(json.dumps(saved, indent=2) + "\n")
    return saved


def verify(continued: bool = False) -> dict:
    target = PREFIX_CERTIFICATE if continued else CERTIFICATE
    saved = json.loads(target.read_text())
    for record in saved["cases"]:
        variables, clauses = numbered_formula(record["zeros"], continued)
        order = record["literal_map"]
        assert sorted(order) == list(range(1, variables + 1))
        kind = "prefix" if continued else "word"
        path = HERE / f"suffix-{kind}-{record['zeros']}-proof.drat"
        assert record["proof_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
        renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
        checked = check_proof(variables, renamed, path)
        assert (variables, len(clauses), checked) == (
            record["variables"], record["clauses"], record["checked_RUP_additions"])
    assert [case["zeros"] for case in saved["cases"]] == [0, 1, 2]
    return {"cases": [{key: record[key] for key in ("zeros", "variables", "clauses", "checked_RUP_additions")}
                      for record in saved["cases"]]}


if __name__ == "__main__":
    if sys.argv[1:] == ["--produce"]:
        report = produce()
    elif sys.argv[1:] == ["--produce-prefix"]:
        report = produce(True)
    else:
        report = verify(sys.argv[1:] == ["--verify-prefix"])
    print(json.dumps({"cases": [{key: record[key] for key in ("zeros", "variables", "clauses", "checked_RUP_additions")}
                                for record in report["cases"]]}))
