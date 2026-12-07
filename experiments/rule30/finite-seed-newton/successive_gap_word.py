"""Numbered-gate certificate excluding adjacent zero-entry gaps of three."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from first_fresh_key import RUPChecker, check_proof
from successive_short_gaps import DEBTS
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
INPUT_WIDTH = 45
PROOF = HERE / "successive-gap-word-proof.drat"
CERTIFICATE = HERE / "successive-gap-word-certificate.json"


def numbered_formula() -> tuple[int, list[tuple[int, ...]]]:
    variables = INPUT_WIDTH
    row = list(range(1, INPUT_WIDTH + 1))
    clauses = [(row[7], -row[8])]
    microsteps = 4 * (len(DEBTS) - 1)
    for time in range(microsteps + 1):
        if time % 4 == 0:
            debt = DEBTS[time // 4]
            relays = sum(2 << (7 * j) for j in range(debt))
            for j in range(7 * debt):
                clauses.append((row[j] if relays >> j & 1 else -row[j],))
            core = row[7 * debt:]
            clauses.append(tuple(-core[j] if 2 >> j & 1 else core[j] for j in range(7)))
            for cap in sorted(cap_states()):
                clauses.append(tuple(-core[j] if cap >> j & 1 else core[j] for j in range(14)))
            if time < microsteps:
                clauses.extend(((-row[0],), (row[1],)))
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
    assert len(row) == 73
    return variables, clauses


def complete_proof(variables: int, clauses: list[tuple[int, ...]]) -> None:
    lines = [line[2:] if line.startswith("i ") else line for line in PROOF.read_text().splitlines()]
    assert lines[-1] == "0"
    checker = RUPChecker(variables, clauses)
    for index, line in enumerate(lines[:-1], 1):
        fields = line.split()
        if fields[0] == "d":
            continue
        clause = tuple(map(int, fields[:-1]))
        assert checker.proves(clause), f"unchecked clause at line {index}"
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


def produce() -> dict:
    variables, clauses = numbered_formula()
    if RUPChecker(variables, clauses).proves(()):
        PROOF.write_text("0\n")
        order = list(range(1, variables + 1))
    else:
        import z3

        with TemporaryDirectory(prefix="rule30-successive-gaps-") as directory:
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
            status = solver.check()
            print(f"numbered successive-gap word: {status}", flush=True)
            assert status == z3.unsat
            del solver
        order = [mapping[j] for j in range(1, variables + 1)]
        renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
        complete_proof(variables, renamed)
    renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
    checked = check_proof(variables, renamed, PROOF)
    saved = {"substance": "certified finite computation", "debts": list(DEBTS),
             "input_width": INPUT_WIDTH, "full_final_width": 73, "microsteps": 28,
             "variables": variables, "clauses": len(clauses), "checked_RUP_additions": checked,
             "literal_map": order, "proof_sha256": hashlib.sha256(PROOF.read_bytes()).hexdigest()}
    CERTIFICATE.write_text(json.dumps(saved, indent=2) + "\n")
    return saved


def verify() -> dict:
    saved = json.loads(CERTIFICATE.read_text())
    assert saved["debts"] == list(DEBTS)
    assert (saved["input_width"], saved["full_final_width"], saved["microsteps"]) == (45, 73, 28)
    assert saved["proof_sha256"] == hashlib.sha256(PROOF.read_bytes()).hexdigest()
    variables, clauses = numbered_formula()
    order = saved["literal_map"]
    assert sorted(order) == list(range(1, variables + 1))
    renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c) for c in clauses]
    checked = check_proof(variables, renamed, PROOF)
    assert (variables, len(clauses), checked) == (saved["variables"], saved["clauses"], saved["checked_RUP_additions"])
    return {key: saved[key] for key in ("variables", "clauses", "checked_RUP_additions")}


def entry_bound_53() -> dict:
    from consumption_spacing import verify as verify_spacing

    proof = verify()
    spacing = verify_spacing()
    assert spacing["zero_entry_gap_lower_bound"] == 3
    old_bound = spacing["maximum_entries_by_53"]
    possible = [0] + [e for e in range(1, old_bound + 1)
                      if 2 + 3 * (e - 1) + (e - 1) // 2 <= 53]
    maximum = max(possible)
    assert maximum == 15
    return {"substance": "proved finite count bound with checked local certificates",
            "horizon": 53, "maximum_entries_by_53": maximum,
            "maximum_counterexample_width_by_53": 4 * maximum - 1,
            "successive_gap_word": proof}


if __name__ == "__main__":
    report = produce() if sys.argv[1:] == ["--produce"] else verify()
    print(json.dumps({key: value for key, value in report.items() if key != "literal_map"}))
